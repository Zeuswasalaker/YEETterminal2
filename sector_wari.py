"""Sector WARI: published multifactor sector ETF readings."""
import pandas as pd
import streamlit as st
import published_data

SECTOR_SOURCE_URL = 'https://unusualwhales.com/option-flow-alerts?is_bid_side=false&is_multi_leg=false&is_otm=true&limit=250&min_ask_perc=0.7&min_dte=2&min_premium=10000&ticker_symbol=XLK%2CXLF%2CXLE%2CXLV%2CXLY%2CXLP%2CXLI%2CXLB%2CXLU%2CXLRE%2CXLC&vol_greater_oi=true&watchlist_name=Orange%20Swan%20Sector%20WARI'

SECTORS = {
    'XLK':'Technology','XLF':'Financials','XLE':'Energy',
    'XLV':'Health Care','XLY':'Consumer Discretionary',
    'XLP':'Consumer Staples','XLI':'Industrials','XLB':'Materials',
    'XLU':'Utilities','XLRE':'Real Estate','XLC':'Communication Services'
}


def render_filtered_sample(day, snapshot):
    """A separate, unweighted sample; never pass it off as sector WARI-10."""
    founders = published_data.load('founders.json')
    orange = published_data.load('orange_swan_summary.json')
    meme = published_data.load('meme_swan.json')
    groups = {}
    def add(group, ticker, calls, puts, count, source):
        if count <= 0 or calls + puts <= 0:
            return
        groups.setdefault(group, []).append((ticker, calls, puts, count, source))
    if str(founders.get('flow_as_of',''))[:10] == day:
        mapping = {'NVDA':'Semiconductors / equipment','COHR':'Semiconductors / equipment',
                   'MRNA':'Biotech','META':'Interactive media / streaming',
                   'NFLX':'Interactive media / streaming','BE':'Fuel cells / clean power'}
        for ticker, group in mapping.items():
            row = founders.get('flow_summary',{}).get(ticker,{})
            add(group,ticker,row.get('call_premium',0),row.get('put_premium',0),row.get('observations',0),'Six broad filters')
    if str(snapshot.get('flow_imported_at',''))[:10] == day:
        # RAMBO event matches can repeat the same contracts across events.
        # Use only the broadest single AMD event cohort, never sum event cohorts.
        amd = [e.get('flow_summary',{}) for e in snapshot.get('event_matches',[]) if e.get('ticker')=='AMD']
        if amd:
            row = max(amd,key=lambda v:v.get('observations',0))
            add('Semiconductors / equipment','AMD',row.get('call_premium',0),row.get('put_premium',0),row.get('observations',0),'RAMBO event-matched subset')
    # Industry ETF stands alone: its alert filter differs from the broad CSV filters.
    for row in orange.get('summary',[]):
        if row.get('date')==day and row.get('ticker')=='SMH':
            add('Semiconductor ETF','SMH',row.get('call_premium',0),row.get('premium',0)-row.get('call_premium',0),row.get('prints',0),'Orange Swan')
    meme_groups={'RIVN':'Electric vehicles','HOOD':'Retail brokerage','WEN':'Restaurants','IREN':'AI / data center infrastructure'}
    for row in meme.get('summary',[]):
        ticker=row.get('ticker')
        if row.get('date')==day and ticker in meme_groups:
            add(meme_groups[ticker],ticker,row.get('call_premium',0),row.get('put_premium',0),row.get('observations',0),'Meme Swan')
    if not groups:
        return
    st.subheader('Filtered industry flow · available sample')
    st.caption('Observed call/put premium only. Selected names and partial filter windows, not a weighted WARI-10 reading, a sector-wide census or a matched baseline. Single-name samples cannot establish industry-wide pressure.')
    result=[]
    for group, records in groups.items():
        calls=sum(x[1] for x in records); puts=sum(x[2] for x in records)
        n=sum(x[3] for x in records)
        result.append({'Industry / basket':group,'Names':', '.join(x[0] for x in records),
                       'Call premium':calls,'Put premium':puts,'Call share':calls/(calls+puts),
                       'Lean':'CALL' if calls>puts else 'PUT' if puts>calls else 'BALANCED',
                       'Observations':n,'Sources':', '.join(sorted({x[4] for x in records}))})
    result.sort(key=lambda row:row['Call premium']+row['Put premium'],reverse=True)
    table=pd.DataFrame(result)
    st.dataframe(table.style.map(lambda v:'color: #80d5a0; font-weight: bold' if v=='CALL' else 'color: #f09196; font-weight: bold' if v=='PUT' else 'color: #aeb8b5',subset=['Lean']),hide_index=True,width='stretch',
        column_config={'Call premium':st.column_config.NumberColumn(format='dollar'),
                       'Put premium':st.column_config.NumberColumn(format='dollar'),
                       'Call share':st.column_config.NumberColumn(format='percent')})
    st.bar_chart(table.set_index('Industry / basket')[['Call premium','Put premium']],color=['#80d5a0','#f09196'],stack=False)
    st.caption('Source summaries are not combined across overlapping tickers. AMD is an event-matched subset, not all AMD flow. Premium totals are captured-window totals, not necessarily trades executed on the selected date. No missing data are imputed.')



def render_historical_variance(day, index_rows, sector_rows):
    """Compare like-for-like saved filter summaries, not mixed feed totals."""
    st.subheader('Historical flow variance')
    st.caption('Current reading minus the mean of up to 20 earlier qualifying captures. A minimum of five historical captures and three current observations is required for a variance flag. Partial sessions; not time-matched.')
    history = []
    baskets = [
        ('Orange Swan','orange_swan_summary.json', {'Semiconductors (SMH)':{'SMH'},'China internet':{'BABA','JD'}}),
        ('Meme Swan','meme_swan.json', {'Electric vehicles':{'RIVN','LCID'},'Retail brokerage (HOOD)':{'HOOD'},'Restaurants (WEN)':{'WEN'},'AI / data centers':{'IREN','CRWV'},'Meme retail':{'GME','AMC','KOSS'},'Space / aerospace':{'RKLB','ACHR'}})
    ]
    def summarize(items):
        out={}
        for date, ticker, calls, premium, n in items:
            if premium<=0 or n<=0 or not 0<=calls<=premium:
                continue
            v=out.setdefault(date,[0,0,0,set()])
            v[0]+=calls;v[1]+=premium;v[2]+=n;v[3].add(ticker)
        return out
    def compare(name, source, samples, weighted=False):
        if day not in samples:
            return
        cur=samples[day]
        # Compare only dates on which exactly the same observed basket members appeared.
        past=[(d,v) for d,v in sorted(samples.items()) if d<day and v[2]>=3 and v[3]==cur[3]][-20:]
        baseline=sum(v[0]/v[1] for d,v in past)/len(past) if len(past)>=5 else None
        current=cur[0]/cur[1]
        gap=(current-baseline)*100 if baseline is not None else None
        status='Thin current sample' if cur[2]<3 else 'Insufficient history' if baseline is None else 'Call shift' if gap>=20 else 'Put shift' if gap<=-20 else 'Within threshold'
        history.append({'Basket':name,'Source':source,'Names':', '.join(sorted(cur[3])),
                        'Current':current,'Baseline':baseline,'Shift (pp)':gap,
                        'Prior captures':len(past),'Observations':cur[2],'Signal':status})
    for source, filename, groups in baskets:
        raw=published_data.load(filename).get('summary',[])
        for name, tickers in groups.items():
            items=[]
            for row in raw:
                if row.get('ticker') not in tickers:
                    continue
                calls=row.get('call_premium',0)
                premium=row.get('premium',calls+row.get('put_premium',0))
                items.append((row['date'],row['ticker'],calls,premium,row.get('prints',row.get('observations',0))))
            compare(name,source,summarize(items))
    for ticker, name in SECTORS.items():
        items=[]
        for row in sector_rows:
            if row.get('ticker')!=ticker:
                continue
            try:
                share=float(row['weighted_call_share']); n=int(row['alerts'])
                if 0<=share<=1 and n>0 and float(row['premium'])>0:
                    items.append((row['date'],ticker,share,1,n))
            except (KeyError,TypeError,ValueError):
                continue
        compare(name,'Weighted WARI-10',summarize(items),True)
    current=next((r for r in index_rows if r['date']==day),None)
    past=sorted([r for r in index_rows if r['date']<day and r.get('alerts',0)>=3],key=lambda r:r['date'])[-20:]
    if current and len(past)>=5:
        baseline=sum(r['score'] for r in past)/len(past)
        a,b,c=st.columns(3)
        a.metric('SPY weighted WARI',f"{current['score']:.2f} / 10")
        b.metric('SPY historical mean',f"{baseline:.2f} / 10")
        c.metric('SPY change vs mean',f"{current['score']-baseline:+.2f}",delta_color='off')
    if history:
        frame=pd.DataFrame(history)
        frame['Abs shift']=frame['Shift (pp)'].abs()
        frame=frame.sort_values('Abs shift',ascending=False,na_position='last').drop(columns='Abs shift')
        st.dataframe(frame.style.map(lambda v:'color: #80d5a0; font-weight:bold' if v=='Call shift' else 'color: #f09196; font-weight:bold' if v=='Put shift' else 'color: #aeb8b5',subset=['Signal']),hide_index=True,width='stretch',
            column_config={'Current':st.column_config.NumberColumn(format='percent'),'Baseline':st.column_config.NumberColumn(format='percent'),'Shift (pp)':st.column_config.NumberColumn(format='%+.1f')})
    else:
        st.info('No comparable historical filter samples for this date.')
    st.caption('Orange Swan and Meme Swan are premium-only proxies; weighted ETF rows use WARI-10 where available. The 20-percentage-point flag is an exploratory threshold, not a calibrated trading signal. Missing days are excluded, not treated as zero. Single-name samples are not industry-wide readings.')


def render():
    st.markdown('<h1 class="rambo-title">SECTOR WARI</h1><div class="subhead">Find the pressure hiding beneath the index.</div>', unsafe_allow_html=True)
    st.caption('Orange Swan Sector WARI · dedicated sector ETF filter · WARI-10')
    st.link_button('Open Orange Swan Sector WARI in UW', SECTOR_SOURCE_URL)
    st.caption('The original Orange Swan political basket remains separate. New sector readings require verified captures from the dedicated filter.')
    snapshot = published_data.load('snapshot.json')
    index = published_data.load('index_wari_snapshot.json')
    rows = snapshot.get('sector_wari_sessions', [])
    dates = sorted({r['date'] for r in rows} | {r['date'] for r in index.get('wari10_sessions', [])})
    if not dates:
        st.info('No published sessions available.')
        return
    day = published_data.latest_session('Session', dates, key='sector_wari_session')
    idx = next((r for r in index.get('wari10_sessions', []) if r['date']==day), None)
    if idx:
        st.metric('Index WARI reference', f"{idx['score']:.1f} / 10")
        st.caption('Index capture through '+str(idx.get('flow_as_of','unknown'))+' Pacific')
    with st.expander('Legacy filtered samples (not dedicated Sector WARI)'):
        render_historical_variance(day, index.get('wari10_sessions', []), rows)
        render_filtered_sample(day, snapshot)
    st.subheader('Weighted sector ETF readings')
    by_ticker = {r['ticker']:r for r in rows if r['date']==day and r['ticker'] in SECTORS}
    board = []
    for ticker, sector in SECTORS.items():
        r = by_ticker.get(ticker)
        score = None
        if r:
            try:
                share = float(r['weighted_call_share'])
                if 0 <= share <= 1 and int(r['alerts']) > 0 and float(r['premium']) > 0 and r.get('flow_as_of'):
                    score = 10 * share
            except (ValueError, TypeError, KeyError):
                pass
        matched = bool(score is not None and idx and r.get('window_start') and r.get('window_start')==idx.get('window_start') and r.get('flow_as_of')==idx.get('flow_as_of'))
        board.append({'ETF':ticker,'Sector':sector,'WARI / 10':score,
                      'Pressure': 'No reading' if score is None else 'CALL' if score>5 else 'PUT' if score<5 else 'BALANCED',
                      'Premium':float(r['premium']) if score is not None else None,
                      'Alerts':int(r['alerts']) if score is not None else None,
                      'vs Index':score-float(idx['score']) if matched else None,
                      'Through (PT)':r.get('flow_as_of') if score is not None else None})
    frame = pd.DataFrame(board)
    valid = frame.dropna(subset=['WARI / 10']).sort_values('WARI / 10',ascending=False)
    a,b,c = st.columns(3)
    a.metric('Sectors captured',f'{len(valid)} / 11')
    b.metric(':green[Strongest call lean]', '—' if valid.empty or valid.iloc[0]['WARI / 10']<=5 else valid.iloc[0]['ETF'])
    c.metric(':red[Strongest put lean]', '—' if valid.empty or valid.iloc[-1]['WARI / 10']>=5 else valid.iloc[-1]['ETF'])
    st.dataframe(frame.sort_values('WARI / 10',ascending=False,na_position='last').style.map(lambda v: 'color: #80d5a0; font-weight: bold' if v=='CALL' else 'color: #f09196; font-weight: bold' if v=='PUT' else 'color: #aeb8b5', subset=['Pressure']),hide_index=True,width='stretch',
        column_config={'WARI / 10':st.column_config.ProgressColumn(min_value=0,max_value=10,format='%.1f'),
                       'Premium':st.column_config.NumberColumn(format='dollar'),
                       'vs Index':st.column_config.NumberColumn(format='%+.1f')})
    if valid.empty:
        st.info('Sector flow has not been published for this session. Missing readings are not neutral scores.')
    else:
        st.bar_chart(valid.assign(Calls=valid['WARI / 10'].where(valid['WARI / 10']>5), Puts=valid['WARI / 10'].where(valid['WARI / 10']<5), Balanced=valid['WARI / 10'].where(valid['WARI / 10']==5)).set_index('ETF')[['Calls','Puts','Balanced']],color=['#80d5a0','#f09196','#9ba7a2'])
    st.caption('Relative gaps are displayed only when the sector and index capture windows match. ETF flow is a proxy for sector activity, not a census of constituent stocks.')
    with st.expander('Method and coverage'):
        st.write('Sector WARI uses the published weighted call share from the same premium, expiry urgency and strike-distance methodology as Index WARI-10. Scores describe captured options pressure, not expected returns or reversal probabilities. Partial captures and thin samples require caution.')
        st.write('Publication input: sector_wari_sessions in snapshot.json; each row requires date, ticker, weighted_call_share, premium, alerts and flow_as_of. Supply window_start for matched comparisons. Deduplicate observations before aggregation and preserve capture coverage.')
