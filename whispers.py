import published_data
"""Research leads from the supplied RAMBO screens."""
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import json

import streamlit as st

DATA = Path(__file__).parent / 'data'
CAP_LIMIT = 20_000_000_000
MIN_DTE = 7
MIN_ORDERS = 3

def tape_time(value):
    for fmt in ('%H:%M:%S', '%I:%M:%S %p'):
        try:
            return datetime.strptime(str(value), fmt).strftime('%H:%M:%S')
        except ValueError:
            pass
    return None

def load(name):
    try:
        return published_data.load(name) if name in published_data.ALLOWED else json.loads((DATA / name).read_text())
    except (OSError, ValueError):
        return {}

MAX_FILL_GAP = timedelta(minutes=10)


def distinct_orders(orders):
    """Group a chain of nearby executions without assuming a broker identity."""
    contracts = {}
    seen = {}
    for row in orders:
        clock = tape_time(row.get('time'))
        if not clock:
            continue
        key = (row['date'], row.get('underlying_symbol', '').strip().upper(),
               row.get('side', 'ASK').upper(), row['type'][0].upper(),
               float(row['strike']), row['expiry'])
        filters = {name.strip() for name in (row.get('filters') or '').split(',') if name.strip()}
        record_id = row.get('record_id')
        if record_id and (key, record_id) in seen:
            seen[key, record_id].update(filters)
            continue
        if record_id:
            seen[key, record_id] = filters
        stamp = datetime.strptime(clock, '%H:%M:%S')
        contracts.setdefault(key, []).append((stamp, row, filters))

    groups = []
    for fills in contracts.values():
        previous = None
        for stamp, row, filters in sorted(fills, key=lambda fill: fill[0]):
            if previous is None or stamp - previous > MAX_FILL_GAP:
                groups.append([])
            groups[-1].append((stamp, row, filters))
            previous = stamp

    result = []
    for group in groups:
        # Components can overlap aggregate prints. Use a conservative premium.
        _, largest, _ = max(group, key=lambda fill: float(fill[1]['premium']))
        names = set().union(*(filters for _, _, filters in group))
        result.append(dict(largest, time=group[-1][0].strftime('%H:%M:%S'),
                           filters=', '.join(sorted(names))))
    return sorted(result, key=lambda row: (row['date'], row['time']))


def screened_candidates(candidates):
    screened = []
    for candidate in candidates:
        orders = distinct_orders(candidate['orders'])
        if len(orders) >= MIN_ORDERS:
            screened.append(dict(candidate, orders=orders))
    return screened


def leads(prints, caps, events, day, today, min_dte=MIN_DTE, pending=False, earnings_days=None, earnings_checked_through=None):
    earnings_days = earnings_days or {}
    earnings_checked_through = earnings_checked_through or {}
    cutoff = (date.fromisoformat(today) + timedelta(days=min_dte)).isoformat()
    grouped = {}
    for p in prints:
        if not p.get('date') or (day and p['date'] != day) or p['date'] > today or p.get('side') != 'ASK':
            continue
        ticker = p.get('underlying_symbol')
        kind = str(p.get('type', '')).lower()[:1]
        if kind in ('c','p') and (ticker not in caps or 0 < caps[ticker] <= CAP_LIMIT):
            grouped.setdefault(ticker, []).append(p)
    result = []
    for ticker, orders in grouped.items():
        if len({p['type'].lower()[0] for p in orders}) != 1:
            continue
        # Exclude earnings-day prints and contracts that span a known earnings date.
        earnings_dates = set(earnings_days.get(ticker, ()))
        earnings_dates.update(e['date'] for e in events if e.get('ticker') == ticker
                              and e.get('date') and (e.get('earnings_related') or 'earnings' in e.get('category','').lower()
                              and 'non-earnings' not in e.get('category','').lower()))
        active = distinct_orders([p for p in orders if p.get('expiry','') >= cutoff
                                  and not p.get('earnings_related')
                                  and not any(p['date'] <= e <= p['expiry'] for e in earnings_dates)])
        if len(active) < MIN_ORDERS:
            continue
        covered = [p for p in active if p['expiry'] <= earnings_checked_through.get(ticker,'')]
        verified = ticker in caps and len(covered) >= MIN_ORDERS
        if verified == pending:
            continue
        if verified:
            active = covered
        linked = [e for e in events if e.get('ticker') == ticker and e.get('status') == 'Confirmed'
                  and not e.get('earnings_related') and 'corporate action' not in e.get('category','').lower()
                  and any(max(today,p['date']) <= e.get('date','') <= p['expiry'] for p in active)]
        result.append((ticker, active, linked))
    def rank(lead):
        ticker, orders, linked = lead
        latest = max((p['date'], p.get('time','')) for p in orders)
        return (latest, bool(linked), len(orders), sum(p['premium'] for p in orders))

    return sorted(sorted(result, key=lambda lead: lead[0]), key=rank, reverse=True)

def order_row(ticker, p):
    return {'Contract': f"{ticker} {p['strike']:g}{p['type'][0].lower()} {datetime.fromisoformat(p['expiry']).strftime('%-m/%-d/%Y')}",
            'Last print (PT)': f"{p['date']} {p.get('time','')}",
            'Peak print': str(p.get('premium_display') or f"${p['premium']:,.0f}"),
            'Filters': p.get('filters','')}

def render():
    st.title('🤫 Wells Fargo Whispers')
    st.caption('Same contract and side, same day, up to 10 minutes between prints counts as one group across filters. Each group shows the latest time and largest single premium. Groups estimate order activity, not unique buyers.')
    published=load('whispers_candidates.json')
    if published:
        st.write('Smaller names with at least three order groups backing the same direction, with time left for the thesis to play out.')
        st.caption(f"Checked {published['as_of']} · Minimum {published['min_dte']} calendar days to expiry · Saved candidate list")
        for label,key in [('Qualified Whispers','qualified'),('Flow leads · verification pending','pending')]:
            st.subheader(label)
            candidates = screened_candidates(published.get(key, []))
            if not candidates:st.info('No candidates in this group.')
            for candidate in candidates:
                ticker=candidate['ticker'];orders=candidate['orders']
                kind='calls' if orders[0]['type'].lower().startswith('c') else 'puts'
                with st.container(border=True):
                    st.subheader(('📞 ' if kind=='calls' else '🩸 ')+ticker)
                    st.write(f"{len(orders)} grouped {kind} · ${sum(p['premium'] for p in orders):,.0f} estimated premium")
                    if key=='pending':st.caption('Market cap or earnings coverage through expiry still needs verification.')
                    if candidate['events']:st.caption('RAMBO: '+', '.join(e['title'] for e in candidate['events']))
                    st.dataframe([order_row(ticker,p) for p in reversed(orders)],hide_index=True,use_container_width=True)
        return
    st.write('Smaller names with at least three order groups backing the same direction, and time left for the thesis to play out. Newest qualifying order comes first. A verified non-earnings catalyst breaks ties but is optional.')
    s, meta = load('snapshot.json'), load('whispers.json')
    today = datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat()
    prints = s.get('prints',[])
    days = sorted({p['date'] for p in prints if p.get('date') and p['date'] <= today}, reverse=True)
    if not days:
        st.info('No saved RAMBO orders yet.')
        return
    selected = st.selectbox('Scan window', ['All saved history', *days])
    day = None if selected == 'All saved history' else selected
    caps, earnings_days = {}, {}
    for observed_day, session in meta.get('sessions',{}).items():
        for ticker in session.get('earnings_day',[]):
            earnings_days.setdefault(ticker, set()).add(observed_day)
    for observed_day, session in sorted(meta.get('sessions',{}).items()):
        if observed_day <= (day or today):
            caps.update(session.get('caps',{}))
    st.caption(f'Saved RAMBO sample: {days[-1]} through {days[0]}.')
    min_dte = st.slider('Minimum calendar days to expiry', min_value=2, max_value=30, value=MIN_DTE)
    st.caption('Three ask-side order groups must each clear the expiry buffer. Orders spanning a known earnings date are excluded. Opposing ask-side flow anywhere in the selected window disqualifies the ticker. Duplicate filter hits count once. Qualified Whispers require verified market cap up to $20B and earnings coverage through expiry.')
    rows = leads(prints, caps, s.get('events',[]), day, today, min_dte, earnings_days=earnings_days, earnings_checked_through=meta.get('earnings_checked_through',{}))
    if not rows:
        st.info('No fully verified Whispers in this window.')
    pending = leads(prints, caps, s.get('events',[]), day, today, min_dte, pending=True, earnings_days=earnings_days, earnings_checked_through=meta.get('earnings_checked_through',{}))
    top = rows[0] if rows else (pending[0] if pending else None)
    if top:
        ticker, orders, events = top
        direction = 'calls' if orders[0]['type'].lower().startswith('c') else 'puts'
        status = 'Top Whisper' if rows else 'Top flow lead · verification pending'
        with st.container(border=True):
            st.subheader(f'⭐ {status}: {ticker}')
            st.write(f"**{len(orders)} grouped {direction}** across "
                     f"**{len({p['date'] for p in orders})} sessions** · "
                     f"**${sum(p['premium'] for p in orders):,.0f}** in approximate premium.")
            if events:
                st.caption('RAMBO: ' + ', '.join(e['title'] for e in events))
            if not rows:
                st.caption('Research lead only. Market cap and earnings calendar still need review.')
    if pending:
        st.subheader('Flow matches · verification pending')
        st.caption('These names cleared the flow and expiry checks. They still need verified market cap or earnings coverage through contract expiry.')
        st.dataframe([{'Ticker': ticker, 'Side': orders[0]['type'].lower()[0].upper(),
                       'Orders': len(orders), 'Sessions': len({p['date'] for p in orders}),
                       'Latest order (PT)': max(f"{p['date']} {p.get('time','')}" for p in orders).strip(),
                       'Approx. premium': sum(p['premium'] for p in orders),
                       'RAMBO': ', '.join(e['title'] for e in events)}
                      for ticker, orders, events in pending], hide_index=True, width='stretch')
        ticker = st.selectbox('Inspect corroborating orders', [r[0] for r in pending])
        orders = next(r[1] for r in pending if r[0] == ticker)
        st.dataframe([order_row(ticker,p) for p in reversed(orders)], hide_index=True, width='stretch')
    for ticker, orders, events in rows:
        calls = orders[0]['type'].lower().startswith('c')
        with st.container(border=True):
            st.subheader(('📞 ' if calls else '🩸 ') + ticker)
            st.caption(f"${caps[ticker]/1e9:g}B displayed market cap · {len(orders)} grouped {'call' if calls else 'put'} orders")
            for e in events:
                st.write(f"🪃 {e['date']} · {e['title']}")
                if e.get('url'):
                    st.link_button('Company source ↗',e['url'])
            if not events:
                st.caption('No confirmed RAMBO match in saved coverage.')
            st.dataframe([order_row(ticker,p) for p in orders], hide_index=True, width='stretch')
    st.caption('Premium is rounded. Copies of the same order do not count as corroboration. Ask-side prints may be hedges or part of activity outside this sample.')


