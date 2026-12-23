# QuantLab V4 — notebook research
[V4 notebook](QuantLab-V4.ipynb) · [V5 follow-up](../version-05/QuantLab-V5.ipynb) · [Evaluation JSON](models/v4_report.json) · [Data guide](../version-02/docs/README.md#dataset-and-reproducibility)

V4 studies option range, realized volatility, implied volatility and premium regime using CatBoost. This is research, not order execution. The historical replay was used in earlier research; a fresh holdout is needed.

## Run locally
Open the V4 notebook from the repository root or version-04; select Python 3.13 with the V4 requirements and run top to bottom. For V5, start from the root or version-05. Neither notebook downloads data or installs packages.

The optional `python run_v4.py` retrains and overwrites files in `models/`; `python -m unittest -v` checks saved research artifacts after training.


Training reads the existing [TradeMarkk dataset](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) in `version-02/data/trademarkk`. For a fresh checkout, populate this cache using the data setup in [V2.7](../version-02/QuantLab-V2.7.ipynb) or place the NIFTY spot file at `index/NIFTY.parquet` and 28 weekly files under `options/NIFTY/YYYY-MM-DD.parquet` within the cache. Expiry files run from 25 November 2025 through 2 June 2026. See the [data terms](../version-02/docs/README.md#dataset-and-reproducibility) for educational, noncommercial use.

Training writes three trusted local joblib bundles, one sample CSV, and the JSON report to `models/`. Only the report is included in source control. Always train your own bundles. Loading an untrusted joblib can execute code.

## Replay results

The two expanding tests covered **18 sessions from 29 April to 27 May 2026**, with 15,087 eligible contract snapshots. Outcome counts differ because prices or IV can be missing. The same calendar period appeared in earlier research. Adjacent windows and nearby strikes are correlated, and two of the last expiry files have partial session coverage. These results need replication on new sessions.

| Forecast | Rows | Model MAE | Persistence MAE | R² |
| --- | ---: | ---: | ---: | ---: |
| 30 min premium high minus low | 14,982 | ₹11.44 | ₹15.98 | 0.331 |
| 30 min realized volatility | 14,982 | 3.47 pp | 4.31 pp | 0.841 |
| 15 min implied volatility | 14,934 | 0.589 pp | 0.617 pp | 0.922 |
| 15 min constant-spot valuation | 14,934 | ₹13.08 | ₹13.13 | — |

MAE is mean absolute error. Lower is better. Persistence repeats the most recent comparable observation. Volatility errors are in percentage points. The high IV R² measures fit to IV levels. It cannot be read as 92% direction accuracy.

### Engine A · Range and realized volatility

CatBoost estimates the 10th, 50th and 90th percentiles of the future high minus low in rupees. Raw coverage was 75.67%. Adjusting the interval by a fraction of its width using calibration errors brought test coverage to **79.68%** for the nominal 80% band, averaging ₹35.66 wide. This band forecasts the size of a range. It does not give the upper and lower levels of the option price. The second regressor estimates the square root of the sum of 30 squared one-minute option log returns, without annualizing.

### Engine B · IV and valuation

A regressor predicts the change from current annualized Black–Scholes IV. The scenario uses that predicted IV, current spot and time remaining at the future close. Market minus scenario value includes time decay. It cannot establish an arbitrage opportunity. The IV solver uses a safeguarded Newton step and bisection, calendar time through 15:30 IST, a fixed 6.5% rate and zero dividend yield. Invalid IV observations remain missing. Theta is per calendar day and vega is per percentage point.

### Engine C · Selective 30-minute regime

The three labels are bearish expansion, chop and bullish expansion. Expansion requires a premium move of at least the larger of ₹2 and 1.5 times the trailing 15-minute average bar width. Put moves are sign-reversed for a directional proxy. This is a premium-based label, not observed spot direction.

The policy considers one nearest paired ATM call within 25 points every 40 minutes from the 09:45 bar through 14:25. It can go long on bullish expansion and short on bearish expansion. The eight possible slots per session do not overlap. One of 122 candidates lacked a complete future window. On 121 labeled slots, accuracy was **35.54%** versus **29.75%** using each training fold's majority class. Macro precision, recall and F1 were 30.82%, 32.08% and 30.87%. The report contains per-class scores and the confusion matrix in bear, chop, bull order.

| Simulation | Priced trades | Win rate | Net per unit | Profit factor |
| --- | ---: | ---: | ---: | ---: |
| Calibrated policy | 0 | — | — | — |
| Without confidence cutoff | 99 | 51.52% | −₹1.48 | 0.84 |
| Always short at eligible slots | 121 | 55.37% | −₹0.62 | 0.93 |

Cutoffs from 0.35 through 0.85 in 0.05 steps compete on calibration net per unit. They must earn a positive net and cover at least 50 priced trades and two per session on average. Neither fold qualified. The 2–8 trades/day goal was missed. Zero trades provide no estimate of profitability.

The simulation assumes one lot, ₹20 per order and ₹0.15 per side per unit for slippage. The cost model uses 75 units through the December 2025 weekly cycle and 65 thereafter. [NSE lot revision](https://nsearchives.nseindia.com/content/circulars/FAOP70616.pdf). Sell-side STT changes from 0.10% to 0.15% on 1 April 2026. The model also includes buyer stamp duty, SEBI fees and GST on services. [NSE levies](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies). Exchange and IPFT charges together use ₹3,553 per crore per side. [NSE transaction charges](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf). Recorded closes cannot verify fills, spreads, margin availability or actual broker charges.

## Data and timing

- The loader selects one front expiry per trading date and seven strikes around the first completed spot bar. The PCR and skew describe that local strip. OI often prints every third minute. We lag it by one minute, treat zero as unavailable and allow the previous positive reading for up to four additional minutes within a continuous contract session.
- Inputs are completed one-minute bars stamped at bar open in IST. Decision time is bar close.  The entry proxy is the next close. IV and valuation use the close 15 minutes after entry. Range, realized volatility and regime use 30 minutes after entry. Gaps break rolling windows.
- The research grid uses every fifth minute after 30 minutes of history and a minimum premium of ₹5. The 662,964 input option bars yielded 105,193 eligible rows over 126 sessions. Features exclude future outcomes.
- The first replay used 19 training, four calibration and three test expiry groups. The second used 22, four and two respectively. Earlier outcomes are available to the later fold. No test row tunes its own model or cutoff. The saved bundles correspond to the final fold.

