# QuantLab V4 · NIFTY option range and volatility

[Main notebook](version-04/QuantLab-V4.ipynb) · [Evaluation](version-04/models/v4_report.json) · [Methods](version-04/README.md) · [Data guide](version-02/docs/README.md)

QuantLab uses CatBoost to estimate how much NIFTY call and put premiums vary over short periods. **The 30-minute range forecast reduced mean absolute error by 28.44%**, from ₹15.98 to ₹11.44. It beat the previous-range baseline in all five test expiry groups. The 15-minute premium estimate improved by only ₹0.05 per unit.

## Latest results

Two chronological tests covered **18 sessions from 29 April to 27 May 2026**. Each test used earlier expiries for training and a separate period for calibration. The full dataset contained 105,193 eligible observations across 126 sessions.

| Forecast | Evaluated rows | Model MAE | Baseline MAE | Error reduction | R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| 30-minute premium range | 14,982 | ₹11.44 | ₹15.98 | 28.44% | 0.331 |
| 30-minute realized volatility | 14,982 | 3.47 pp | 4.31 pp | 19.48% | 0.841 |
| 15-minute implied volatility | 14,934 | 0.589 pp | 0.617 pp | 4.42% | 0.922 |
| 15-minute premium assuming unchanged spot | 14,934 | ₹13.08 | ₹13.13 | 0.37% | — |

MAE means mean absolute error. Lower is better. The baseline repeats the last comparable observation. Volatility errors use percentage points (pp). Error reductions use unrounded values from the [evaluation report](version-04/models/v4_report.json). Missing future prices and implied volatility account for the different row counts.

### How often did the range fall inside the interval?

The model estimates the **difference between the high and low premiums** over 30 minutes. The intervals describe uncertainty in that difference. Increasing the coverage target from 80% to 90% increased the average interval width by ₹7.88.

| Contracts | Range MAE | 80% target · observed | Mean width | 90% target · observed | Mean width |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calls (CE) | ₹12.03 | 79.49% | ₹35.94 | 88.74% | ₹43.87 |
| Puts (PE) | ₹10.85 | 79.87% | ₹35.39 | 88.37% | ₹43.22 |
| Combined | ₹11.44 | 79.68% | ₹35.66 | 88.55% | ₹43.55 |

**The 90% interval missed its target by 1.45 percentage points.** Neither coverage nor R² measures directional accuracy or the probability of a profitable trade.

### Limits of the evidence

Earlier experiments used these dates. Nearby strikes and overlapping windows are correlated, so the row counts overstate the number of independent observations. The results need confirmation on new sessions. This study does not evaluate futures, hedging or daily returns.

## Run the notebook

Use Python 3.13. Follow the [data guide](version-02/docs/README.md) to place the TradeMarkk spot file and 28 option files in the local cache. From the repository root, run the following commands.

```powershell
python -m pip install -r notebook-requirements.txt
python -m jupyterlab
```

Open [QuantLab-V4.ipynb](version-04/QuantLab-V4.ipynb) and run all cells. To train and check the results without Jupyter, use the same environment and run these commands from the repository root.

```powershell
python version-04/run_v4.py
python -m unittest discover -s version-04 -p "test_v4.py" -v
```

Both training paths refresh the local model bundles, sample CSV and JSON report. Only the report is tracked in `version-04/models/`. The original V1 input files are preserved separately. Retired classifiers and experiment notebooks remain available in Git history.
