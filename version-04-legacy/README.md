[QuantLab](../README.md) / [Research index](../README.md#version-index) / **V4 · Archived dashboard**

# Interactive NIFTY options replay

**[Run locally](#run-locally)** · [Presentation guide](#three-minute-presentation) · [Upload CSV](#upload-a-slice) · [Original notebook](QuantLab-V4.ipynb) · [Report](models/v4_report.json)

Replay historical candles, reveal the outcome and inspect simulated trading costs. The dashboard uses the original three-model implementation and has no order execution. Neither calibration window supported a profitable cutoff with enough examples.

> [!IMPORTANT]
> Prepare the shared data with the [current V4 notebook](../version-04/QuantLab-V4.ipynb), then train the dashboard separately. Open the [local dashboard](http://127.0.0.1:8000) after the server starts.

## Run locally

Use Python 3.13. From the repository root, run these commands in PowerShell. Skip installation and training when your environment and local bundles already exist.

```powershell
Set-Location version-04-legacy
python -m pip install -r requirements.txt
python run_v4.py
python -m unittest -v check_dashboard
python -m uvicorn app_v4:app --host 127.0.0.1 --port 8000 --reload
```

Open the dashboard and choose a strike and side. Hover over the chart for prices. **Model audit** compares forecasts, simulated costs, classification results, individual expiries and the earlier notebooks. **Sample CSV** downloads the same historical inputs used in the explorer. API documentation is at [/docs](http://127.0.0.1:8000/docs).

Training reads the existing [TradeMarkk dataset](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) in `version-02/data/trademarkk`. For a fresh checkout, populate this cache using the data setup in [V2.7](../version-02/QuantLab-V2.7.ipynb) or place the NIFTY spot file at `index/NIFTY.parquet` and 28 weekly files under `options/NIFTY/YYYY-MM-DD.parquet` within the cache. Expiry files run from 25 November 2025 through 2 June 2026. See the [data terms](../version-02/docs/README.md#dataset-and-reproducibility) for educational, noncommercial use.

Training writes three trusted local joblib bundles, one sample CSV, the candidate replay CSV and the JSON report to `models/`. Only the report is included in source control. Always train your own bundles. Loading an untrusted joblib can execute code.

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
- Inputs are completed one-minute bars stamped at bar open in IST. The UI shows decision time at bar close. The entry proxy is the next close. IV and valuation use the close 15 minutes after entry. Range, realized volatility and regime use 30 minutes after entry. Gaps break rolling windows.
- The research grid uses every fifth minute after 30 minutes of history and a minimum premium of ₹5. The 662,964 input option bars yielded 105,193 eligible rows over 126 sessions. Features exclude future outcomes.
- The first replay used 19 training, four calibration and three test expiry groups. The second used 22, four and two respectively. Earlier outcomes are available to the later fold. No test row tunes its own model or cutoff. The dashboard serves the final fold bundles.

## Upload a slice

Send a CSV or Parquet using **Upload data** or POST a multipart field named `file` to `/predict`. Use one session and one weekly expiry within seven days. Include at least 31 continuous traded minutes and both CE and PE at a common strike. For comparable results start at 09:15 and include the seven opening strikes. End by the 14:58 bar. Up to 50 eligible contracts are returned for the last timestamp. The app accepts 8 MiB and 50,000 rows maximum.

```text
timestamp,expiry,strike,option_type,open,high,low,close,volume,open_interest,spot_close,spot_high,spot_low
```

Repeat the aligned spot values for every contract at that minute. No labels are needed. Uploaded files are processed locally. The app has no market feed.


## Three-minute presentation

1. **0–30 seconds** — Select Opening expansion. Point out NIFTY spot, strike, Greeks, candles, volume and the purple closing-price band.
2. **30–75 seconds** — Explain the largest median range contributions. Hover for raw feature names. Reveal actual and compare the terminal close and high–low range separately.
3. **75–120 seconds** — Select Midday chop. Show why the trading filter stayed off. In Backtest switch from zero costs to 2026 costs. Unfiltered trades were already slightly negative before costs.
4. **120–150 seconds** — Return to Explorer. Download Sample CSV and load it through Upload CSV / Parquet. This release supports NIFTY weekly options only.
5. **150–180 seconds** — Open Research audit. Explain the repeated dates, 18 replay sessions and why the strongest directional score still failed the trading filter.

The slider covers 25 complete scheduled calls from the final test block. Opening expansion and midday chop are handpicked by outcome for illustration. The third bookmark uses the largest bullish or bearish score. None are independent validation. Each forecast uses only bars through the selected minute. The reveal fetches a separate 31-bar path including the one-minute execution lag. The purple endpoint band uses the calibration 80th percentile of absolute terminal change divided by trailing range, scaled by the current trailing range. Its square-root interpolation is illustrative. The 79.68% coverage figure belongs only to Engine A's range-size interval. The replay Parquet files are generated locally by the training runner.

## Historical notebooks

The retired regime studies remain in Git history. Open [V5](https://github.com/Idhant-Mehta/QuantLab/blob/aba280be98c1165877efb2d7f937a40b51ff332c/version-05/QuantLab-V5.ipynb) or [V6](https://github.com/Idhant-Mehta/QuantLab/blob/aba280be98c1165877efb2d7f937a40b51ff332c/version-06/QuantLab-V6.ipynb) to review their saved results.

---

[Project home](../README.md) · [Main notebook](../version-04/QuantLab-V4.ipynb) · [Data guide](../version-02/docs/README.md)
