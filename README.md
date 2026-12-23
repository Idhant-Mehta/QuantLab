# QuantLab V4 · NIFTY option range and volatility

[Main notebook](version-04/QuantLab-V4.ipynb) · [Version index](#version-index) · [Setup](#setup) · [Evaluation](version-04/models/v4_report.json) · [Methods](version-04/README.md) · [Data guide](version-02/docs/README.md)

**Start with the [executed notebook](version-04/QuantLab-V4.ipynb).** It contains the full Python implementation, saved tables and four charts. Sections 5 and 6 compare forecast errors, show a historical example and examine coverage across expiry groups. You can read the results without installing dependencies or downloading the dataset.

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

## Version index

**V4 is the main model.** V5 and V6 explored different classification questions. Their higher version numbers indicate when the experiments ran. Comparing direction accuracy with V4's range error would mix different prediction tasks.

| Version | Open a notebook | What it studies |
| --- | --- | --- |
| V1 | [Revised V1](version-01/QuantLab.ipynb) · [Original release](https://github.com/Idhant-Mehta/QuantLab/blob/v1.0.0/QuantLab.ipynb) | Premium forecasts on the bundled JSON files |
| V2 | [Pilot](version-02/previous/QuantLab-V2.ipynb) · [External data](version-02/previous/QuantLab-V2-External.ipynb) · [2.1](version-02/previous/QuantLab-V2.1.ipynb) · [2.2](version-02/previous/QuantLab-V2.2.ipynb) | New data sources and longer training history |
| V2.3–2.7 | [2.3](version-02/QuantLab-V2.3.ipynb) · [2.4](version-02/experiments/QuantLab-V2.4.ipynb) · [2.5](version-02/experiments/QuantLab-V2.5.ipynb) · [2.6](version-02/QuantLab-V2.6.ipynb) · [2.7](version-02/QuantLab-V2.7.ipynb) | Five-minute forecasts, confidence filters and baseline comparisons |
| V3 | [3.0](version-03/QuantLab-V3.0.ipynb) · [3.1](version-03/QuantLab-V3.1.ipynb) · [3.2](version-03/QuantLab-V3.2.ipynb) | Two-stage predictions, feature selection and longer horizons |
| **V4 current** | **[Main notebook](version-04/QuantLab-V4.ipynb)** | **Option range, volatility and calibrated intervals** |
| V4 archive | [Original study](version-04-legacy/QuantLab-V4.ipynb) · [Dashboard](version-04-legacy/README.md) | Three models including the retired regime classifier |
| V5 and V6 | [V5](version-05/QuantLab-V5.ipynb) · [V6](version-06/QuantLab-V6.ipynb) | Confidence, coverage and market regime experiments |
| Additional research | [Model review](QuantLab-Model-Review.ipynb) | Historical regime diagnostics using the extended cache |

## Setup

Use Python 3.13. From the repository root, run the following commands.

```powershell
python -m pip install -r notebook-requirements.txt
python -m jupyterlab
```

Open [QuantLab-V4.ipynb](version-04/QuantLab-V4.ipynb). The notebook checks 29 local Parquet files against embedded SHA-256 checksums. On a fresh checkout, set `DOWNLOAD_MISSING = True` in the setup cell to retrieve missing files (about 100 MB total), or follow the [data guide](version-02/docs/README.md) to prepare the cache manually. Restart the kernel and run all cells.

The command-line runner expects the cache to exist. With the same Python environment, run these commands from the repository root.

```powershell
python version-04/run_v4.py
python -m unittest discover -s version-04 -p "test_v4.py" -v
```

Both training paths refresh the local model bundles, sample CSV and JSON report. Only the report is tracked in `version-04/models/`. The tests also run before training using generated example bars for the feature checks.

### Run the archived studies

Install the additional notebook dependencies with `python -m pip install -r archive-requirements.txt`. Open each notebook in a fresh kernel from its own folder. The standalone model review runs from the repository root.

- V1 and the V2 pilot run offline. For later V2 and V3 experiments, check the [data guide](version-02/docs/README.md) and the notebook's setup cells. Some runs download over 900 MB.
- The original V4, V5 and V6 use the same 29 data files as the main notebook. They import the three-model code in `version-04-legacy/` and keep their results separate from the current model. The [dashboard guide](version-04-legacy/README.md) covers its extra dependencies and local training.
- The [model review](version-02/docs/README.md#model-review-inputs) needs the V2.7 cache and five additional files. Raw external data and fitted model bundles stay local.
