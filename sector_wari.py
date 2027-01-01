"""Sector WARI: published multifactor sector ETF readings."""
import pandas as pd
import streamlit as st
import published_data

SECTORS = {
    'XLK':'Technology','XLF':'Financials','XLE':'Energy',
    'XLV':'Health Care','XLY':'Consumer Discretionary',
    'XLP':'Consumer Staples','XLI':'Industrials','XLB':'Materials',
    'XLU':'Utilities','XLRE':'Real Estate','XLC':'Communication Services'
}

def render():
    st.markdown('<h1 class="rambo-title">SECTOR WARI</h1><div class="subhead">Find the pressure hiding beneath the index.</div>', unsafe_allow_html=True)
    st.caption('Sector ETF options · WARI-10 · 0 put pressure / 5 balanced / 10 call pressure')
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
