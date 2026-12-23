# QuantLab

<p align="center"><strong>NIFTY options · Range and volatility forecasts</strong><br>
Python 3.13 &nbsp; / &nbsp; PyTorch + CatBoost &nbsp; / &nbsp; Jupyter</p>

<p align="center">
<a href="hybrid/QuantLab.ipynb"><strong>Open hybrid notebook</strong></a> &nbsp; · &nbsp;
<a href="#setup">Quick start</a> &nbsp; · &nbsp;
<a href="#latest-results">Results</a> &nbsp; · &nbsp;
<a href="#version-index">All versions</a> &nbsp; · &nbsp;
<a href="version-02/docs/README.md">Data guide</a>
</p>

## How wide will the next 30 minutes be?

QuantLab estimates the difference between the highest and lowest premiums of a NIFTY call or put over 30 minutes, after a one-minute delay. The **hybrid model reduced mean absolute error from ₹11.44 to ₹11.14** versus V4 on 14,982 matched observations. It improved on V4 in 12 of 18 sessions and four of five expiry groups.

![Validation and replay errors for all six candidates. The selected blend had the lowest error in both comparisons.](hybrid/comparison.png)

## Latest results

| Historical evaluation | Observations | V4 MAE | Hybrid MAE | Error reduction |
| --- | ---: | ---: | ---: | ---: |
| 18 sessions, April–May 2026 | 14,982 | ₹11.44 | **₹11.14** | 2.63% |
| 9 scored sessions, longer-dated June sample | 3,503 | ₹9.56 | **₹9.07** | 5.10% |

The blend won on earlier validation data. It combines a GRU using 30 candles and K-Means context (63.36%), two CatBoost forecasts (16.27% and 14.21%) and the previous range (6.16%). Percentages are rounded. The saved GPU run used 211,124 historical snapshots across 259 sessions, including training and evaluation.

The 80% and 90% intervals covered 78.65% and 88.89% of observed ranges in the main replay. These historical results measure range size. They do not establish direction accuracy or trading profitability. Previous studies examined these periods.

**[Read the executed notebook](hybrid/QuantLab.ipynb)** · [Saved predictor](hybrid/selected.joblib) · [Data guide](version-02/docs/README.md) · [V4 benchmark](#v4-benchmark)

## Setup

Use Python 3.13 from the repository root. The saved tables and figures are visible on GitHub without installing anything.

```powershell
python -m pip install -r hybrid/requirements.txt
python -m jupyterlab
```

Open [hybrid/QuantLab.ipynb](hybrid/QuantLab.ipynb). On a fresh checkout, set `DOWNLOAD_MISSING = True` in section 1 and run all cells. The notebook verifies the inputs before training. The GRU uses CUDA when available and otherwise runs on CPU. The published run used PyTorch 2.9.1+cu128 and CatBoost 1.2.8. Different environments can produce different weights.

> [!IMPORTANT]
> Running all cells replaces the tracked `hybrid/selected.joblib` with a locally trained model. Keep a separate copy if you want to compare runs. Only load trusted joblib files. Section 6 shows the scoring function and a reload check.

### Run V4

**1. Launch JupyterLab** from the repository root with Python 3.13.

```powershell
python -m pip install -r notebook-requirements.txt
python -m jupyterlab
```

**2. Prepare the data.** Open [QuantLab-V4.ipynb](version-04/QuantLab-V4.ipynb). The notebook checks 29 local Parquet files against embedded SHA-256 checksums. On a fresh checkout, set `DOWNLOAD_MISSING = True` in the setup cell to retrieve missing files (about 100 MB total), or follow the [data guide](version-02/docs/README.md) to prepare the cache manually. Restart the kernel and run all cells.

**3. Optional command-line run.** Once the data is cached, retrain and run the six checks from the project root. Skip the first command to run only the checks.

```powershell
python version-04/run_v4.py
python -m unittest discover -s version-04 -p "test_v4.py" -v
```

Both training paths refresh the local model bundles, sample CSV and JSON report. Only the report is tracked in `version-04/models/`. The tests also run before training using generated example bars for the feature checks.

## V4 benchmark

![V4 error reductions across four forecasts](version-04/docs/errors.png)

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

**The hybrid is the main range model.** V4 provides the benchmark and separate volatility forecasts. Earlier studies measured price error or direction accuracy. V4 measures range and volatility error, so the scores are not directly comparable.

| Version | Open a notebook | What it studies |
| --- | --- | --- |
| **Hybrid** | **[Main notebook](hybrid/QuantLab.ipynb)** | **30-minute range, model comparison and calibrated intervals** |
| [V4](version-04/README.md) | [Benchmark notebook](version-04/QuantLab-V4.ipynb) | Option range, volatility and calibrated intervals |
| [V1](version-01/README.md) | [Revised V1](version-01/QuantLab.ipynb) · [Original release](https://github.com/Idhant-Mehta/QuantLab/blob/v1.0.0/QuantLab.ipynb) | Premium forecasts on the bundled JSON files |
| [V2](version-02/previous/README.md) | [Pilot](version-02/previous/QuantLab-V2.ipynb) · [External data](version-02/previous/QuantLab-V2-External.ipynb) · [2.1](version-02/previous/QuantLab-V2.1.ipynb) · [2.2](version-02/previous/QuantLab-V2.2.ipynb) | New data sources and longer training history |
| [V2.3–2.7](version-02/README.md) | [2.3](version-02/QuantLab-V2.3.ipynb) · [2.4](version-02/experiments/QuantLab-V2.4.ipynb) · [2.5](version-02/experiments/QuantLab-V2.5.ipynb) · [2.6](version-02/QuantLab-V2.6.ipynb) · [2.7](version-02/QuantLab-V2.7.ipynb) | Five-minute forecasts, confidence filters and baseline comparisons |
| [V3](version-03/README.md) | [3.0](version-03/QuantLab-V3.0.ipynb) · [3.1](version-03/QuantLab-V3.1.ipynb) · [3.2](version-03/QuantLab-V3.2.ipynb) | Two-stage predictions, feature selection and longer horizons |
| V4 archive | [Original study](version-04-legacy/QuantLab-V4.ipynb) · [Dashboard](version-04-legacy/README.md) | Three models including the retired regime classifier |
| Additional research | [Model review](QuantLab-Model-Review.ipynb) | Historical regime diagnostics using the extended cache |


### Run the archived studies

Install the additional notebook dependencies with `python -m pip install -r archive-requirements.txt`. Open each notebook in a fresh kernel from its own folder. The standalone model review runs from the repository root.

- V1 and the V2 pilot run offline. For later V2 and V3 experiments, check the [data guide](version-02/docs/README.md) and the notebook's setup cells. Some runs download over 900 MB.
- The original V4 uses the same 29 data files as the main notebook. The [dashboard guide](version-04-legacy/README.md) covers its extra dependencies and local training.
- The [model review](version-02/docs/README.md#model-review-inputs) needs the V2.7 cache and five additional files. Raw external data and archived model bundles stay local.

[Back to top](#quantlab)
