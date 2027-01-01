import published_data
import base64
import hashlib
import hmac
import html
import json
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st
from PIL import Image
from rambo import normalize, match

ROOT = Path(__file__).parent
LOGO = next((p for p in [ROOT/'assets'/'yeet-logo.png', ROOT/'assets'/'yeet-logo.jpeg', ROOT/'assets'/'yeet-logo.jpg'] if p.exists()), None)
st.set_page_config(page_title='The YEET | Terminal', page_icon=Image.open(LOGO) if LOGO else 'Y',layout='wide')

st.html(ROOT / 'terminal.css')


def masthead():
    st.markdown('<div class="terminal-brand"><b>YEET</b><span>TERMINAL</span></div>', unsafe_allow_html=True)
    st.image(str(ROOT / 'assets' / 'wireframe-whale.png'), width='stretch')


def secret(key):
    try: return st.secrets.get(key,'')
    except Exception: return ''


# Member access is checked before loading research or rendering navigation.
access = secret('ACCESS_PASSWORD')
if not access:
    st.error('Member access is temporarily unavailable.')
    st.stop()
if not st.session_state.get('reader_access'):
    with st.container(key='entry'):
        masthead()
        with st.form('member_access', clear_on_submit=True):
            password = st.text_input('Member access password', type='password')
            submitted = st.form_submit_button('Enter Terminal')
    if submitted:
        if hmac.compare_digest(password.encode('utf-8'), str(access).encode('utf-8')):
            st.session_state['reader_access'] = True
            st.rerun()
        else:
            st.error('Password not recognized.')
    st.stop()


seed = published_data.load('snapshot.json')
snapshot_revision = hashlib.sha256(json.dumps(seed,sort_keys=True).encode()).hexdigest()
if 'snapshot' not in st.session_state or st.session_state.get('snapshot_revision') != snapshot_revision:
    st.session_state.snapshot=seed
    st.session_state.snapshot_revision=snapshot_revision
data=st.session_state.snapshot
today=datetime.now(ZoneInfo('America/Los_Angeles')).date().isoformat()

if st.session_state.get('workspace_page') in (None, 'PARI'):
    st.session_state.workspace_page='Prestige'

# Preserve the current selection for sessions open during the rename.
if st.session_state.workspace_page == 'Wells Fargo Whispers':
    st.session_state.workspace_page = 'Really Good Flow'

with st.sidebar:
    masthead()
    for label,hint,key in [('Prestige','SPY contract watchlist','prestige'),('RAMBO','Company events and whale activity','rambo'),('RAMBO Calendar','Browse catalysts by date','calendar'),('Index WARI','Whale activity versus index price','wari'),('Sector WARI','Sector ETF options pressure','sector_wari'),('Orange Swan','Semis and China versus the market','orange'),('MEME LAB','Meme Swan and the GME console','rocket'),('Really Good Flow','Smaller names with one-sided flow','whispers'),('Filter Control','All ten Unusual Whales source screens','filter_control'),('Changelog','What changed in the Terminal','changelog')]:
        with st.container(key='nav_'+key):
            if st.button(label,key='go_'+key,width='stretch',help=hint):
                st.session_state.workspace_page=label
    with st.container(key='nav_founders'):
        if st.button('Founder perks',key='go_founders',width='stretch'):
            st.session_state.workspace_page='OG/Founder Perks'
    with st.container(key='milt_tools'):
        with st.expander('milt stuff'):
            for label in ['Upload & publish','Event research','My tickers']:
                if st.button(label,key='admin_nav_'+label,width='stretch',disabled=True):
                    st.session_state.workspace_page=label
page=st.session_state.workspace_page
selected={'Prestige':'prestige','RAMBO':'rambo','RAMBO Calendar':'calendar','WARI':'wari','Index WARI':'wari','Sector WARI':'sector_wari','Orange Swan':'orange','MEME LAB':'rocket','Really Good Flow':'whispers','Changelog':'changelog','Filter Control':'filter_control','OG/Founder Perks':'founders'}.get(page)
if selected:
    st.html(f'<style>[data-testid="stSidebar"] .st-key-nav_{selected} button {{background:var(--paper);color:var(--ink)}}</style>')

def admin():
    st.caption('milt stuff · Read-only for now.')
    return False

def download_snapshot():
    st.download_button('Download publishable snapshot',json.dumps(data,indent=2),file_name='snapshot.json',mime='application/json')
    st.caption('Uploads update your current session. To update the shared site, replace data/snapshot.json in GitHub with this download. Persistent shared storage is a later integration.')

def emphasize_summary(value):
    text=str(value)
    lead, separator, rest=text.partition('. ')
    if separator:
        return '<strong>'+html.escape(lead+'.')+'</strong> '+html.escape(rest)
    return html.escape(text)

def company_heading(ticker):
    symbol=str(ticker).upper().lstrip('$')
    safe=html.escape(symbol)
    # Local, reviewed company icons; unknown tickers get an honest text badge.
    known={'SMTC','NVTS','IBRX','NET','ORCL','ATI','TSEM'}
    asset=ROOT/'assets'/(symbol.lower()+'-logo.png') if symbol in known else None
    if asset and asset.exists():
        encoded=base64.b64encode(asset.read_bytes()).decode('ascii')
        badge=f'<img src="data:image/png;base64,{encoded}" alt="{safe} company icon">'
    else:
        badge=f'<span aria-label="{safe} ticker monogram">{safe}</span>'
    return f'<div class="company-heading"><div class="company-badge">{badge}</div><span class="ticker rambo-ticker">${safe}</span></div>'

def flow_label(direction):
    labels={'Call-side':'Calls spotted','Put-side':'Puts spotted','Mixed':'Calls & puts','Unclear':'Needs a closer look'}
    label=labels.get(direction,html.escape(str(direction)))
    tone={'Call-side':'call','Put-side':'put'}.get(direction,'neutral')
    return f'<span class="flow-{tone}">{label}</span>'

if page=='RAMBO Calendar':
    from rambo_calendar import render
    render(data, company_heading)
elif page in ('WARI','Index WARI'):
    import importlib
    import index_wari
    importlib.reload(index_wari).render()
elif page=='Sector WARI':
    from sector_wari import render
    render()
elif page=='Orange Swan':
    from wari import render
    render(mode='orange')
elif page=='MEME LAB':
    from rocket_lab import render
    render()
elif page=='Really Good Flow':
    import importlib
    import whispers
    importlib.reload(whispers).render()
elif page=='Filter Control':
    from filter_sources import render
    render()
elif page=='Changelog':
    from changelog import render
    render()
elif page=='RAMBO':
    if data.get('flow_scope'):st.caption('Flow checked '+data.get('flow_imported_at','')+' · '+data['flow_scope'])
    st.markdown('<div class="eyebrow">THE YEET / RESEARCH TERMINAL</div><h1 class="rambo-title">RAMBO</h1><div class="subhead"><strong>Relations and Meeting</strong> Buy Opportunities</div><div class="rambo-intro">Big meetings. Whale money. Let’s connect the dots.</div>',unsafe_allow_html=True)
    c1,c2=st.columns([3,1])
    query=c1.text_input('Find a ticker',placeholder='$SMTC, $NVTS, $IBRX…').strip().upper().lstrip('$')
    historical=c2.toggle('Oct 14 view',value=False,help='See the board as it looked on October 14, rather than filtering events by today’s date.')
    as_of=seed['research_as_of'] if historical else today
    results=match(data['events'],data['prints'],as_of)
    if data.get('publication_mode')=='dashboard_summaries':
        results=[dict(e,days_until=(date.fromisoformat(e['date'])-date.fromisoformat(as_of)).days)
                 for e in data.get('event_matches',[]) if e['end_date']>=as_of]
    st.caption(f"Option data added: {data.get('flow_imported_at','Unknown')} · Company events checked: {data.get('events_checked_at','Unknown')} · Showing events from {as_of}")
    if today>data['research_as_of']: st.caption('Saved board · Prices and event details may have changed since this update.')
    company_count=len(set(p['underlying_symbol'] for p in data['prints']))
    if data.get('publication_mode')=='dashboard_summaries':company_count=data['flow_counts']['companies']
    record_count=data.get('flow_counts',{}).get('records',len(data['prints']))
    st.markdown(f'<div class="rambo-stats"><div class="rambo-stat"><div class="stat-label">Events to watch</div><div class="stat-number">{len(results)}</div><div class="stat-detail">Company events lined up with option dates</div></div><div class="rambo-stat"><div class="stat-label">Companies in the data</div><div class="stat-number">{company_count}</div><div class="stat-detail">Tickers in the saved option activity</div></div><div class="rambo-stat"><div class="stat-label">Observations analyzed</div><div class="stat-number">{record_count}</div><div class="stat-detail">Recorded alerts, not individual whales</div></div></div>',unsafe_allow_html=True)
    category=st.selectbox('What kind of events?',['All company events (no earnings)','Investor & analyst meetings only'])
    if query: results=[r for r in results if query in r['ticker']]
    if category.endswith('only'): results=[r for r in results if r['category']=='Investor / analyst']
    if not results: st.info('Nothing lines up here yet. Try another ticker or event type.')
    with st.expander('New here? Here’s the quick version'):
        st.write('RAMBO connects company events with unusual options activity. We look for events happening before the options expire. Earnings announcements are left out.')
        st.write('A ticker is a company’s stock symbol, like $NVDA. Calls are often used to bet on a rise; puts are often used to bet on a fall or protect an investment. The alert alone does not tell us the trader’s whole plan.')
        st.write('An option’s expiration is its deadline. An alert is a recorded piece of option activity, not proof that a separate whale bought in. A match is a research lead, not an automatic trade.')
    if results:
        st.subheader('Events on deck')
        st.caption('The next three company events worth keeping an eye on.')
        soon_columns=st.columns(min(3,len(results)))
        for column,event in zip(soon_columns,results[:3]):
            escape=lambda v: html.escape(str(v))
            days=event['days_until']
            timing='Happening now' if days<=0 else 'Tomorrow' if days==1 else f'In {days} days'
            pretty=datetime.fromisoformat(event['date']).strftime('%b %d, %Y')
            column.markdown(f'<div class="soon-card"><div class="soon-label">{escape(timing)}</div>{company_heading(event["ticker"])}<div class="soon-title">{escape(event["title"])}</div><div class="muted"><strong>{pretty}</strong><br>{flow_label(event["direction"])}</div></div>',unsafe_allow_html=True)
        st.subheader('Event calendar')
    current_month=None
    for event in results:
        month=event['date'][:7]
        if month!=current_month:
            label=datetime.fromisoformat(event['date']).strftime('%B %Y')
            st.markdown(f'<div class="month-heading">{label}</div>',unsafe_allow_html=True)
            current_month=month
        e=lambda v: html.escape(str(v))
        st.markdown(f'<div class="card">{company_heading(event["ticker"])}<h3>{e(event["title"])}</h3><span class="pill">Confirmed event</span><span class="pill">{flow_label(event["direction"])}</span><div class="event-date"><strong>{e(event["date"])}{(" through "+e(event["end_date"])) if event["end_date"]!=event["date"] else ""} · {e(event.get("time","Time not announced"))}</strong></div><p class="muted">{emphasize_summary(event["summary"])}</p></div>',unsafe_allow_html=True)
        with st.expander(f'{event["ticker"]}: contracts, sources and research note'):
            st.write(event['note'])
            st.link_button('Official company source',event['url'])
            if 'flow_summary' in event:
                totals=event['flow_summary']
                st.write(f"{totals['observations']} observations · {totals['calls']} call observations · {totals['puts']} put observations · {event['contracts']} contracts")
                continue
            frame=pd.DataFrame(event['prints'])
            columns=['date','time','strike','type','expiry','side','premium','size','filters','open_interest','volume']
            st.dataframe(frame[[k for k in columns if k in frame]],hide_index=True,width='stretch')
            st.caption('Exact duplicate records removed. Aggregated records may overlap constituent trades. ASK prints do not establish opening buys or prove a hedge. Snapshot OI and volume are not additive.')
            dates=sorted(set(str(p.get('next_earnings_date')) for p in event['prints'] if p.get('next_earnings_date')))
            if dates: st.caption('Earnings dates in uploaded exports, not independently refreshed: '+', '.join(dates))
elif page=='Upload & publish':
    st.markdown('<h1 class="milt-title">milt stuff</h1>',unsafe_allow_html=True)
    st.write('Drop your UW exports in together. The Terminal preserves filter provenance and matches contracts against confirmed event dates.')
    if admin():
        files=st.file_uploader('UW CSV exports',type='csv',accept_multiple_files=True)
        mode=st.radio('Import mode',['Merge into existing history','Replace all flow'])
        if st.button('Import and recalculate',disabled=not files):
            prints,warnings=normalize([(f.name,f.getvalue()) for f in files])
            for warning in warnings: st.warning(warning)
            if prints:
                if mode.startswith('Merge'):
                    index={p['record_id']:p for p in data['prints']}
                    for p in prints:
                        if p['record_id'] in index:
                            p['filters']=', '.join(sorted(set((index[p['record_id']].get('filters','')+', '+p['filters']).split(', '))))
                        index[p['record_id']]=p
                    prints=list(index.values())
                data['prints']=prints
                data['flow_imported_at']=datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(timespec='seconds')
                data['research_as_of']=today
                st.success(f'Imported successfully. {len(prints)} observed records in this session.')
        st.divider()
        download_snapshot()
elif page=='Event research':
    st.markdown('<h1 class="milt-title">milt stuff</h1>',unsafe_allow_html=True)
    st.write('Confirmed non-earnings events drive matches. New discoveries stay in review until the date and event type are verified.')
    st.dataframe(pd.DataFrame(data['events'])[['ticker','title','date','end_date','status','category']],hide_index=True,width='stretch')
    checks=ROOT/'data'/'source_checks.json'
    if checks.exists():
        monitored=json.loads(checks.read_text())
        st.subheader('Scheduled source checks')
        st.dataframe(pd.DataFrame([dict(url=url,**{k:v for k,v in row.items() if k!='text_excerpt'}) for url,row in monitored.items()]),hide_index=True,width='stretch')
        st.caption('A fetched or unchanged page does not reconfirm an event. Page changes require review.')
    else: st.caption('Source monitoring has not run yet. Run Check company event sources in GitHub Actions after upload.')
    if admin():
        with st.form('event'):
            ticker=st.text_input('Ticker').strip().upper()
            title=st.text_input('Event name')
            start=st.date_input('Start date')
            end=st.date_input('End date')
            url=st.text_input('Official source URL')
            category=st.selectbox('Category',['Investor / analyst','Company / technology','Shareholder meeting'])
            summary=st.text_area('What happens at the event')
            verified=st.checkbox('I verified the date and confirmed this is separate from earnings')
            submitted=st.form_submit_button('Add event')
        if submitted:
            if not ticker or not title or not url.startswith('https://') or end<start: st.error('Enter a ticker, title, HTTPS source and valid date range.')
            else:
                data['events'].append(dict(ticker=ticker,title=title,date=start.isoformat(),end_date=end.isoformat(),url=url,category=category,summary=summary,note='Added by Milt.',status='Confirmed' if verified else 'Needs review',earnings_related=False))
                data['events_checked_at']=datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(timespec='seconds')
                st.success('Event added to this session.')
        download_snapshot()
elif page=='My tickers':
    st.markdown('<h1 class="milt-title">milt stuff</h1>',unsafe_allow_html=True)
    st.write('Requested tickers are tracked independently of the broad filters. Membership verification and request delivery will be connected before member launch.')
    if admin():
        requested=st.text_input('Add a ticker to the coverage list').strip().upper()
        if st.button('Add to coverage') and requested:
            data['watchlist']=sorted(set(data.get('watchlist',[])+[requested]))
            st.success('Added to this session. Download the snapshot to publish it.')
        st.write(', '.join(data.get('watchlist',[])) or 'No requested tickers yet.')
        download_snapshot()
elif page=='OG/Founder Perks':
    from founders import render
    render(admin)
elif page=='Prestige':
    # Reload the page module when the hosting entrypoint reruns after publication.
    import importlib
    import prestige
    importlib.reload(prestige).render(admin)




# Published data revision: 2026-11-13 WARI v2 scoring and page-module refresh.

