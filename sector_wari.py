"""Reader for aggregate Sector WARI history. No source trades or model code."""
import json
from pathlib import Path
from statistics import mean, stdev
from math import sqrt
import pandas as pd
import streamlit as st

HISTORY = Path(__file__).parent / 'data' / 'sector_history.json'


def comparable(data, d, key):
    return d not in data['short'] and (key.startswith('@') or d >= data['start'])


def stats(data, d, key):
    days = data['days']
    current = days[d].get(key)
    if not current:
        return {}
    w, calls, puts, orders, *extra = current
    history = [b[key][0] for day,b in days.items()
               if day < d and key in b and comparable(data, day, key)
               and comparable(data, d, key)]
    n = len(history)
    row = dict(WARI=w, Prior=n, Orders=orders, Calls=calls, Puts=puts)
    if extra:
        companies, up, down, top, contracts, repeat = extra
        row.update(Companies=companies, Bull=up, Bear=down, Top=100*top,
                   Contracts=contracts, Repeated=repeat)
    if n:
        avg = mean(history)
        row.update(Mean=avg, Change=w-avg,
                   Percentile=100*sum((v<w)+0.5*(v==w) for v in history)/n)
    if n >= 2:
        sd = stdev(history)
        row['SD'] = sd
        if sd:
            row['Z'] = (w-avg)/sd
    return row


def board(data, day):
    out = {}
    for s in data['sectors']:
        r = stats(data,day,s)
        fund = stats(data,day,'@'+s)
        r.update(ETF=fund.get('WARI'), Check='Unavailable')
        if 'Change' in r and 'Change' in fund:
            product = r['Change']*fund['Change']
            r['Check'] = 'Agrees' if product>0 else 'Opposes' if product<0 else 'Flat'
        out[s] = r
    return out


def priority(r):
    # Descriptive ordering only. Reward participation and comparable coverage.
    side = 'Bull' if r['Z']>0 else 'Bear'
    participation = r[side]/r['Companies']
    return (r['Check']=='Agrees', abs(r['Z'])*sqrt(r['Prior']*r['Orders']*r['Companies'])
            *participation*(1-r['Top']/100))


def number(x):
    return '—' if x is None else f'{x:.2f}'


def render():
    st.markdown('<h1 class="rambo-title">Sector WARI</h1>',unsafe_allow_html=True)
    if not HISTORY.exists():
        st.info('Sector history unavailable.')
        return
    data = json.loads(HISTORY.read_text())
    days = data['days']
    day = st.selectbox('Trading session · Pacific time',sorted(days,reverse=True))
    st.caption('December 2026 · Historical capture · Six stock filters from '+data['start']+
               ' · ETF alerts from December 1. Earlier stock coverage is partial.')
    if not comparable(data,day,'XLK'):
        st.info('Short session or partial stock coverage. No full-day stock ranking.')
    results = board(data,day)
    for sign,title,color in [(1,'Bullish deviations','#91b69f'),(-1,'Bearish deviations','#cf9696')]:
        ranked = sorted([s for s,r in results.items() if sign*r.get('Z',0)>0
                         and r['Companies']>1],key=lambda s: priority(results[s]),reverse=True)
        st.markdown(f'<b style="color:{color}">{title}</b>',unsafe_allow_html=True)
        if not ranked:
            st.caption('No multi-company comparison available.')
        for s in ranked:
            r=results[s]
            st.markdown(f"**{s}**　{r['WARI']:.2f} vs {r['Mean']:.2f}　**{r['Z']:+.2f}σ**")
            st.caption(f"{r['Companies']} companies · {r['Orders']} orders · {r['Prior']} prior sessions · ETF {r['Check'].lower()}")
    st.caption('Ranked by agreement with ETF deviation first, then magnitude adjusted for participation, concentration, orders and history. A positive deviation can still be put-heavy.')
    st.subheader('All sectors')
    table = pd.DataFrame.from_dict(results,orient='index').reindex(list(data['sectors']))
    cols=['WARI','Mean','Change','Z','Prior','ETF','Check','Orders','Companies']
    st.dataframe(table.reindex(columns=cols).round(2),use_container_width=True)
    sector=st.selectbox('Inspect sector',list(data['sectors']),format_func=lambda s:s+' · '+data['sectors'][s])
    industries=sorted({k for d,b in days.items() if d<=day for k in b if k.startswith(sector+'/')})
    key=st.selectbox('Industry basket',[sector]+industries,format_func=lambda k:k.split('/',1)[1] if '/' in k else 'All industries')
    fund='@'+sector
    focus=stats(data,day,key)
    etf=stats(data,day,fund)
    st.subheader('Stocks '+number(focus.get('WARI'))+'　·　'+sector+' '+number(etf.get('WARI')))
    if not focus:
        st.caption('No captured orders in this stock basket.')
    if not etf:
        st.caption('No independent ETF alert in this session.')
    if focus or etf:
        detail=pd.DataFrame({'Stocks':focus,sector:etf}).reindex(['WARI','Mean','SD','Change','Z','Percentile','Prior','Calls','Puts','Orders','Companies','Bull','Bear','Top'])
        st.dataframe(detail.rename(index={'Calls':'Calls $','Puts':'Puts $','Top':'Top co. %','Prior':'Prior days'}).round(2),use_container_width=True,height=530)
    timeline = {d:{'Stocks':b.get(key,[None])[0],sector:b.get(fund,[None])[0],
                   'Stock mean':stats(data,d,key).get('Mean')} for d,b in days.items() if d<=day}
    chart=pd.DataFrame.from_dict(timeline,orient='index').sort_index()
    chart.index=pd.to_datetime(chart.index)
    st.line_chart(chart,color=['#b0b0b0','#92b49d','#777777'])
    with st.expander('Contract summary'):
        if focus:
            st.write(f"{focus['Contracts']} distinct contracts · {focus['Repeated']} with multiple orders")
        st.caption('Contract counts only. Source prints, strikes and trade identifiers stay private.')
    with st.expander('Coverage and interpretation'):
        st.write('WARI above 5 is call-weighted. Below 5 is put-weighted. Bull and Bear count companies on either side of 5. Top shows the largest company’s premium share.')
        st.write('Prior days include only earlier observed full sessions with flow. Missing days are excluded. December 24 is a short session. SD is the sample standard deviation. Percentiles use empirical midranks. Zero dispersion has no Z score.')
        st.write('ETF agreement compares each deviation with its own history. Alerts include bid and ask prints, so direction describes contract type, not trader intent. ETF premiums use rounded display amounts.')
        st.write('Short, uneven samples. No statistical significance or forecast is implied. Industry classifications follow the source. Broad-screen ETFs and funds are excluded.')
        st.caption(f"{data['rows']:,} broad rows captured including boundary pages · {data['removed']:,} overlapping records removed. Earlier history remains incomplete.")
