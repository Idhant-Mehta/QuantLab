# QuantLab V4 · Historical range and volatility

[Open notebook](QuantLab-V4.ipynb) · [Report](models/v4_report.json) · [Data guide](../version-02/docs/README.md)

The [notebook](QuantLab-V4.ipynb) includes the model functions and their saved outputs. Open sections 5 and 6 for the four charts. The notebook also verifies the input files and rechecks predictions after reloading both bundles.

To rerun, follow the [project instructions](../README.md), or use `python run_v4.py` from this directory with the local data already in place. Both paths refresh the two local bundles, example CSV and evaluation JSON. Use `python -m unittest -v` after training. Only the JSON report is tracked in `models/`.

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

| Contracts | Range observations | Range MAE | Prior range MAE | Coverage at 90% target | Mean interval width |
|---|---:|---:|---:|---:|---:|
| Calls | 7,519 | ₹12.03 | ₹16.38 | 88.74% | ₹43.87 |
| Puts | 7,463 | ₹10.85 | ₹15.58 | 88.37% | ₹43.22 |
| Combined | 14,982 | ₹11.44 | ₹15.98 | 88.55% | ₹43.55 |

The second interval uses the 90th percentile of normalized calibration errors. Its coverage fell short of the target. This describes estimated high minus low, without assessing the direction of the move or any hedged portfolio return.

CatBoost estimates the 10th, 50th and 90th percentiles of the future high minus low in rupees. Raw coverage was 75.67%. Adjusting the interval by a fraction of its width using calibration errors brought test coverage to **79.68%** for the nominal 80% band, averaging ₹35.66 wide. This band forecasts the size of a range. It does not give the upper and lower levels of the option price. The second regressor estimates the square root of the sum of 30 squared one-minute option log returns, without annualizing.

### Engine B · IV and valuation

A regressor predicts the change from current annualized Black–Scholes IV. The scenario uses that predicted IV, current spot and time remaining at the future close. Market minus scenario value includes time decay. It cannot establish an arbitrage opportunity. The IV solver uses a safeguarded Newton step and bisection, calendar time through 15:30 IST, a fixed 6.5% rate and zero dividend yield. Invalid IV observations remain missing. Theta is per calendar day and vega is per percentage point.

## Data and timing

- The loader selects one front expiry per trading date and seven strikes around the first completed spot bar. The PCR and skew describe that local strip. OI often prints every third minute. We lag it by one minute, treat zero as unavailable and allow the previous positive reading for up to four additional minutes within a continuous contract session.
- Inputs are completed one-minute bars stamped at bar open in IST. Decision time is bar close.  The entry proxy is the next close. IV and valuation use the close 15 minutes after entry. Range and realized volatility use 30 minutes after entry. Gaps break rolling windows.
- The research grid uses every fifth minute after 30 minutes of history and a minimum premium of ₹5. The 662,964 input option bars yielded 105,193 eligible rows over 126 sessions. Features exclude future outcomes.
- The first replay used 19 training, four calibration and three test expiry groups. The second used 22, four and two respectively. Earlier outcomes are available to the later fold. No test row tunes its own model. The saved bundles correspond to the final fold.
