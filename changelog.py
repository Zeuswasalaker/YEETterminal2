"""Reader-facing, curated release history."""
import streamlit as st

RELEASES = [
    ('January 1, 2027', 'Really Good Flow', [('New name', 'Find the same one-way options flow screen under Really Good Flow in the sidebar. The filters and qualifying criteria are unchanged.')]),
    ('January 1, 2027', 'Sector WARI · December history', [
        ('11 sectors and 98 industry baskets', 'Compare stock flow with independent sector ETF readings across 22 December sessions. Select a date to see only the history available through that day.'),
        ('Coverage', 'December 1 stock data is partial. December 24 was a short session. Both are excluded from full-day stock baselines. The older archive remains incomplete. Political Orange Swan stays separate.')
    ]),
    ('December 31, 2026', 'Intraday Terminal refresh', [["Index WARI","3.49 out of 10 through 8:17 a.m. Pacific. The captured SPY Magic window included 72 alerts and leaned toward puts."],["Orange Swan and Meme Lab","39 Orange Swan alerts and 53 Meme Swan alerts in the captured December 31 windows."],["Prestige","The January 4 SPY $725 put was retired after SPY was observed below its strike. The latest saved price check is $722.95 at 8:04 a.m. Pacific."],["RAMBO and Founder flow","Six CSV exports contained 1,040 distinct records after deduplication. RAMBO matched 30 observations to AMD at CES and five to AMD at Cisco Live EMEA. Founder flow covers nine registered symbols."],["Really Good Flow","Six leads met the published criteria, including the existing earnings checks. Ten additional leads still lacked confirmed earnings coverage."],["News Finder","The latest observed alert was the December 30 AGNC February 19 $7 put, with approximately $105,000 in alert premium at 10:50 a.m. Pacific."]]),
    ('December 4, 2026', 'SPY Magic morning flow through 7:47 a.m. Pacific', [
        ('SPY Magic', '41 verified alerts. Premarket: 7 call alerts, $1.74M in premium. After the open: 21 put alerts, $1.36M, versus 13 call alerts, $1.14M. Totals use rounded source premiums.'),
        ('Morning read', 'Put premium led after the bell. The December 7 732P printed $479K across three alerts. The December 7 732C later printed $546K across three alerts with SPY near 730.'),
        ('Pending', 'December 4 WARI-10, Prestige qualifications, and the remaining Terminal page recalculations are pending.'),
    ]),
    ('November 16, 2026', 'All ten Unusual Whales source screens registered', [
        ('Filter Control', 'Added canonical source links for Orange Swan, SPY In the Money Magic, MEME SWAN, NEWS FINDER, NAUTILUS, FARCRY ULTRA, PSU, Weapons Free PSU, BAT and Freelance Ultra. Each opens the full user-provided Unusual Whales configuration.'),
        ('Data integrity', 'Links do not automatically import authenticated trades. Existing published flow, PRESTIGE, WARI, MEME, RAMBO and PARI observations are preserved; fresh November 16 alerts await verified exports. No synthetic prints or performance figures have been added.'),
    ]),
    ('November 13, 2026', 'Fresh flow, updated bricks and corroborated Really Good Flow', [
        ('Prestige', 'Magic observations merged with verified raw history and completed SPY minute closes including extended hours through 8:13 Pacific. Two additional published put contracts reached ITM. Published results are kept separate from reconstructed history; new current setups and Still Open carryovers retain their individual dates.'),
        ('WARI, Orange Swan and MEME LAB', 'Magic through 8:12 Pacific; Swan captures through 8:04 Pacific. WARI shows no opposing signal in the captured sample. Swan and Meme Swan preserve cumulative history and exclude displayed rows that fail side or ask-share settings. Filtered samples do not represent all market flow.'),
        ('PARI', 'All five configured candle caches refreshed. Short frames use completed November 13 candles; four-hour and daily retain their latest completed November 12 bars.'),
        ('RAMBO, Founders and Really Good Flow', 'All six broad research filters, NEWS FINDER and all six Founder group screens checked. Duplicate filter prints count once. Known aggregate/component overlap counts as one corroboration. Official event sources rechecked, including SC26, Coherent exhibitions and the November 17 technical symposium. Unchecked event records retain their earlier verification dates.')]),
    ('November 12, 2026', 'Fresh flow, reconciled bricks and new event research', [
        ('Prestige', '50 fresh Magic alert observations plus previously saved raw alerts reconciled with completed SPY minute closes including extended hours. 18 additional ITM hits enter reconstructed history. The separately documented published cohort now has 56 post-publication ITM hits, 20 OTM expirations and 1 unresolved Still Open play. The old 750c and 751c cards are retired. An isolated uncorroborated price anomaly was excluded. ITM touches are not trading profits; minute closes can miss intraminute crossings.'),
        ('WARI, Orange Swan and MEME LAB', 'Newest 50-row samples merged with verified history. WARI keeps matched timestamps: yesterday’s captured sample shows bearish divergence; today’s first reading has only one Magic alert. Swan and Meme Swan captures run through 6:39 Pacific. These are filtered samples, not total market flow.'),
        ('PARI', 'All five completed-candle caches refreshed. Short frames, four-hour and daily readings are defensive while the last completed hourly frame leans bullish. Each timeframe keeps its own candle timestamp.'),
        ('RAMBO, Founders and Really Good Flow', 'Six research filters, NEWS FINDER and dedicated Founder group scans merged without counting duplicate filter hits as extra orders. Non-earnings event research adds Coherent’s November 14–18 Neuroscience exhibition and NVIDIA’s November 16 SC26 technical address. Really Good Flow earnings checks remove pre-earnings orders; newest eligible orders sort first. Some IR pages expose no dates, and Coherent IR returned 403, so those limitations remain explicit.')]),
    ('October 22, 2026', 'Fresh sector flow and extended-hours Prestige receipts', [
        ('Prestige', 'Saved completed price checks bring the published tally to 30 ITM hits and 6 verified OTM expirations: 83.3% of resolved plays. Five current setups and seven Still Open carryovers. Premarket and after-hours count; an ITM touch is not a trading profit.'),
        ('Orange Swan and Index WARI', 'Semis and BABA are more call-heavy than the same-session SPY/QQQ sample. Most BABA call premium is June 2028. Magic is 54% call premium while SPY is lower, a provisional bullish divergence. These are filtered samples, not total market capital inflows.'),
        ('RAMBO and Founder coverage', 'All six supplied broad filters refreshed, producing 214 distinct displayed records after deduplication. MRNA clinical/investor events added to RAMBO with mixed call/put evidence. NVIDIA Grace Hopper conference cancellation and October 28 online careers replacement corrected. Founder META, COHR and MRNA receive new broad-filter observations; dedicated pending checks remain pending.'),
        ('PARI', 'All five completed-candle caches refreshed. Five-minute momentum is rising; ten-minute, hourly and four-hour readings remain defensive. Each frame shows its own candle timestamp.')]),
    ('October 21, 2026', 'Fresh flow, three more receipts and updated price context', [
        ('Prestige and Still Open', 'Three published 774 calls, expiring October 21, 23 and 26, reached ITM in saved October 21 observations. The published tally is 25 ITM hits and 5 verified OTM expirations, or 83.3% of resolved plays. At the 12:27 Pacific price check, nine current setups and four published Still Open carryovers remain. Extended-hours observations count; this is an ITM-touch record, not an option-profit rate.'),
        ('WARI and Orange Swan', 'Magic has 279 distinct October 21 alerts through 12:04 Pacific, approximately 5.28 million dollars calls and 5.02 million dollars puts. Rising SPY and slightly call-heavy captured flow produce no opposing signal in the provisional formula. Orange Swan has 71 alerts through 12:04 Pacific, with defensive SPY alongside call-heavy QQQ, semis and China captures.'),
        ('Flow and RAMBO', 'FARCRY ULTRA, WF PSU and NAUTILUS add 143 distinct current-session displayed records after cross-filter deduplication. Selected official event schedules were rechecked. NBIS has no upcoming event listed on its official investor calendar; no event is invented for its large call print. Other filter timestamps and pending Founder checks remain visible.'),
        ('PARI candles', 'Completed five-minute candles through 12:25 Pacific refresh all five timeframe caches. Short frames are defensive while the hourly frame leans bullish. Each timeframe keeps its own candle date; the daily reading uses October 20.')]),
    ('October 20, 2026', 'Fresh flow and corrected extended-hours receipts', [
        ('Prestige history reconciled', 'Recovered SPY minute closes include premarket and after-hours. Three published 773 calls reached ITM in Friday premarket. The revised published tally is 21 ITM hits and 4 verified OTM expirations, or 84% of resolved plays. Three current setups and five Still Open carryovers remain. Historical classifications changed where earlier ITM checks preceded a supposed comeback; those are not added as Prestige wins.'),
        ('WARI and Orange Swan refreshed', 'Magic captured 294 distinct alerts through 11:37 Pacific: approximately $6.90M calls and $9.44M puts against rising SPY. This is bearish divergence, with a provisional 10/100 intensity. Orange Swan retained 57 alerts through 11:39 Pacific; semis were strongly call-heavy. Missing China alerts are not a zero-flow signal.'),
        ('RAMBO research refreshed', 'FARCRY ULTRA, WF PSU and NAUTILUS added 126 distinct displayed records after cross-filter deduplication. SOUN exhibition research joins the board. ServiceNow now[dev] is November 4–5. Rocket Lab no-earlier-than launch dates remain tentative and excluded from confirmed matches. Other filters keep their earlier timestamps.'),
        ('PARI last-good candles refreshed', 'Validated completed candles saved for all five timeframes. Automatic live refresh still takes priority; saved bars preserve their own timestamps when the live source fails.')]),
    ('October 19, 2026', 'Morning receipts and a broader WARI capture', [
        ('Two published 770 calls reached ITM', 'The October 20 and October 22 SPY 770 calls are retired from the active board after an observed 770.01 quote at 08:27:26 Pacific. This confirms an ITM touch, not a trading return or an opening-bell fill.'),
        ('Index WARI refreshed', 'A partial-session capture through 11:55 Pacific contains 270 distinct alert rows. The score is 13/100: little disagreement, with a mild put-heavy flow versus rising SPY mismatch. Historical price volatility provides the price baseline; the flow reference is neutral 50%, not a calibrated broad-SPY flow baseline.'),
        ('Refresh coverage', 'The remaining filter scans, Orange Swan refresh and complete new RAMBO confirmation are pending restored source access. Existing sections retain their prior timestamps.')]),
    ('October 17, 2026', 'More ways to find your next rabbit hole', [
        ('RAMBO Calendar', 'A clickable monthly board with company badges, multi-day events, matching contracts and official sources. Use the arrows to browse months or narrow it to your ticker.'),
        ('WARI gets a home', 'The Whale Alert Risk Indicator now has its own explainer page. A current score stays off the board until the historical inputs and formula are verified.'),
        ('This very page', 'A running list of what changed, so you do not have to play spot-the-difference with the Terminal.')]),
    ('October 16, 2026', 'A cleaner Prestige board', [
        ('In the money, off the active board', 'Saved SPY price checks retire qualifying Prestige contracts once they move in the money after activation. Their history stays saved. Reaching the strike is not the same as a verified trading profit.')]),
]


def render():
    st.markdown('<h1 class="rambo-title">What’s new?</h1>', unsafe_allow_html=True)
    st.markdown('**The Terminal keeps growing. Here’s what we bolted on.**')
    for day, title, changes in RELEASES:
        with st.container(border=True):
            st.caption(day)
            st.subheader(title)
            for name, description in changes:
                st.markdown('**'+name+'**')
                st.write(description)
    st.caption('Feature releases live here. Individual flow refreshes and event checks keep their own timestamps on the relevant boards.')





