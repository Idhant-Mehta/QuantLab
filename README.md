# QuantLab · NIFTY call premium forecasting

[Open the notebook](QuantLab.ipynb) · [Compare models](notebook_models/comparison.csv) · [Inspect test predictions](notebook_models/holdout.csv) · [View the V1.0 snapshot](https://github.com/Idhant-Mehta/QuantLab/tree/v1.0.0)

**Can a machine learning model forecast a NIFTY call option premium more accurately than simply using its last price?** QuantLab tests that question at 1, 5 and 15 minutes using 23,600 one-minute candles. The [Jupyter notebook](QuantLab.ipynb) contains the full experiment, from reading the raw files to explaining a forecast and saving the trained models.

**V1.0 finding** — Ridge reduced the one-minute average error by less than ₹0.001 per forecast. At five and fifteen minutes, the last price was more accurate on all three test dates. The sample does not establish a trading advantage.

## A five-minute forecast in context

At noon IST on 30 October 2026, the NIFTY 23,000 call expiring on 3 November traded at ₹185.85. Huber regression predicted ₹182.23 for 12:05. The actual premium rose to ₹187.00.

![The premium rose to ₹187.00 at 12:05, above the forecast of ₹182.23 and within the estimated range of ₹168.16 to ₹196.29.](docs/forecast-example.png)

The model missed by **₹4.77**, compared with **₹1.15** for the last-price forecast. The actual close fell inside the estimated 80% range even though the model got the direction wrong. Section 7 of the notebook shows how the inputs contributed to this estimate.

## Run the notebook

To browse the saved charts, tables and explanations, open [QuantLab.ipynb](QuantLab.ipynb) directly on GitHub. To retrain locally, use Python 3.13 and the [pinned dependencies](notebook-requirements.txt). The recorded run used Python 3.13.2. A CPU is sufficient.

### Windows PowerShell

```powershell
git clone https://github.com/Idhant-Mehta/QuantLab.git
cd QuantLab
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r notebook-requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

<details>
<summary>macOS or Linux</summary>

```bash
git clone https://github.com/Idhant-Mehta/QuantLab.git
cd QuantLab
python3.13 -m venv .venv
.venv/bin/python -m pip install -r notebook-requirements.txt
.venv/bin/python -m jupyterlab
```

</details>

1. Open **QuantLab.ipynb** in JupyterLab. In VS Code, open the repository folder and select the `.venv` Python kernel.
2. Check the device settings in section 1. The defaults detect CUDA and compare GPU and CPU training when a compatible GPU is available.
3. Choose **Restart Kernel and Run All Cells**. Run from the repository root so the notebook can find [data/](data/).

> [!IMPORTANT]
> Running all cells replaces the nine saved models and five evaluation files in [notebook_models/](notebook_models/). Keep a separate copy of any run you want to compare. The original JSON files stay unchanged.

## Test results

The final test covers **28–30 October 2026**. Each row compares the selected model with a forecast that carries the current premium forward to the same target minute.

| Horizon | Selected model | Forecasts | Model MAE | Last-price MAE | Direction correct | 80% range coverage |
|---|---|---:|---:|---:|---:|---:|
| 1 min | Ridge | 7,644 | **₹2.3787** | ₹2.3794 | 51.96% | 80.46% |
| 5 min | Huber | 7,560 | ₹4.8037 | **₹4.7808** | 51.00% | 81.72% |
| 15 min | Ridge | 7,350 | ₹8.1953 | **₹8.0480** | 49.79% | 84.73% |

- **Mean absolute error (MAE)** averages the size of each miss in rupees per option unit. Bold values indicate the lower error.
- **Direction correct** measures how often the predicted move had the right sign, excluding unchanged actual prices.
- **Range coverage** measures how often the observed premium fell between the lower and upper estimates. The nominal target is 80%.

The [run report](notebook_models/report.json) records the exact scores, dates, input hashes, software versions and device selection. The [test export](notebook_models/holdout.csv) contains all 22,554 forecasts. Its `minute` column is the forecast origin in minutes after midnight IST. Its `minutes` column is the horizon.

## How the experiment works

### Data and features

The [13 input files](data/) cover 62 contract sessions across 14 trading dates in November 2025 and October 2026. The target is a **call option premium**. The dataset contains no underlying NIFTY spot levels or individual stock prices.

The notebook treats Unix timestamps as candle starts and labels completed candles by their closing time in IST. It checks price bounds, volume, duplicate minutes, gaps and clock alignment across strikes. Each session contributes 375 or 385 candles as supplied. No bars are inserted across missing dates.

Each prediction uses 21 completed candles to calculate 14 features covering momentum, candle shape, relative volume, volatility, time of day and days to expiry. The model learns the future price change in units of the recent 20-minute average true range, then converts the estimate back to rupees.

### Model selection

| Stage | Dates | Procedure |
|---|---|---|
| Initial training | 3–11 Nov 2025, six observed dates | Establish the first training window. |
| Walk-forward validation | 12–14 Nov 2025 and 26–27 Oct 2026 | Fit on earlier dates and score every strike on the next date. Repeat five times. |
| Final test | 28–30 Oct 2026 | Freeze the winners trained through 27 October and score all three dates. |
| Refit | All 14 dates | Train the selected algorithms for later sessions. |

Ridge, Huber, Random Forest and XGBoost compete separately at each horizon. The lowest pooled validation MAE selects the trained model. The last-price benchmark remains visible even when it wins overall. The 80% range uses the 80th percentile of the selected model’s absolute validation errors scaled by recent volatility.

Compare the [pooled scores](notebook_models/comparison.csv) with the [individual validation dates](notebook_models/validation_folds.csv) to see how performance varies.

### Optional GPU training

Only XGBoost uses CUDA. Ridge, Huber and Random Forest train on the CPU. The notebook checks the device after a real test fit and again during training.

| Section 1 setting | Effect |
|---|---|
| `REQUESTED_DEVICE = "auto"` | Use CUDA when the probe succeeds, otherwise use CPU. |
| `REQUESTED_DEVICE = "cuda"` | Require CUDA and stop if unavailable. |
| `REQUESTED_DEVICE = "cpu"` | Run all training on CPU. |
| `BENCHMARK = False` | Skip the extra CPU comparison when using CUDA. |

On this small dataset, the CPU completed the 15 matched XGBoost validation fits faster than the RTX 4050 Laptop GPU. GPU training slightly reduced XGBoost’s five-minute error, but the selected models stayed the same. See the [device benchmark](notebook_models/xgboost_devices.csv) for per-fit timings and errors.

## Forecast a later session

Use section 9 after running the setup and model cells. Put new data in an `incoming/` folder at the repository root to keep it separate from training data. This folder is ignored by Git.

1. Supply a JSON file with a `symbol` such as `NSE:NIFTY26N0323000CE` and a `candles` array. Each candle contains `[unix_start_seconds, open, high, low, close, volume]`.
2. Include at least 21 consecutive completed one-minute candles for one contract on a date after **30 October 2026**, the cutoff for the bundled models. The helper uses the latest date in the file.
3. In the last code cell, set `NEW_FILE` to the file path and `EXPIRY` to the verified contract expiry in `YYYY-MM-DD` format. Set `SESSION_END` to `930` for 15:30 IST or `940` for 15:40 IST, according to the session.
4. Choose `MODEL_FAMILY = "best"` for the validation winners or `"xgboost"` for the alternatives. Run the cell to see the forecast and estimated range for each horizon that fits before the close.

| Saved files in [notebook_models/](notebook_models/) | Purpose |
|---|---|
| `replay_*m.joblib` | Reproduce the historical test with models trained through 27 October. |
| `best_*m.joblib` | Forecast later sessions with the winners refit on all 14 dates. |
| `xgboost_*m.joblib` | Try the separately fitted XGBoost alternatives. |

All saved estimators support CPU inference. Only load model files from a trusted source.

## Limits and next experiment

The forecasts overlap in time, and several strikes follow the same underlying index. The 22,554 forecasts therefore represent far fewer independent observations. The three test dates were excluded from model selection in this pipeline, though they were visible during earlier exploratory work.

The next useful test is to freeze the current settings and score newly collected sessions across different market conditions. This notebook measures forecasting error only. It has no live feed, order execution or trading-cost simulation.
