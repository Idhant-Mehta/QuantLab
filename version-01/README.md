[QuantLab](../README.md) / [Research index](../README.md#version-index) / **V1 · Archive**

# Can a model beat the last traded price?

**[Open V1](QuantLab.ipynb)** · [Test results](#test-results) · [Offline inputs](data/) · [Setup](../README.md#run-the-archived-studies)

Ridge reduced one-minute mean absolute error by **₹0.0015** per unit. At five and fifteen minutes, repeating the last close won model selection. The 13 bundled JSON files let you reproduce this comparison offline.

## A five-minute forecast in context

At noon IST on 30 October 2026, the 23,000 call expiring on 3 November traded at ₹185.85. Persistence predicted the same price for 12:05. The recorded price was ₹187.00, an absolute error of ₹1.15.

![The observed premium is inside the estimated range from ₹172.41 to ₹199.29.](docs/forecast-example.png)

## Run Version 01

After [setup](../README.md#run-the-archived-studies), open [QuantLab.ipynb](QuantLab.ipynb) from the project root or this folder and choose **Restart Kernel and Run All Cells**. The notebook works offline with the [13 original JSON files](data/). It uses 21 completed candles to compute 14 features for one contract at a time. A full run replaces only its generated `version-01/results/` files.

The [original evaluation tables](notebook_models/) remain available for reproducibility and the V2 pilot. They use the old selection rule. The updated notebook reads and writes its own local bundles in `results/`.

## Test results

The same three dates appeared in earlier research. Results are descriptive, and the 22,554 forecasts overlap across time and strikes.

| Horizon | Winner | Test rows | MAE | Last-price MAE | Direction on moves | 80% interval coverage |
|---|---|---:|---:|---:|---:|---:|
| 1 minute | Ridge | 7,644 | ₹2.3779 | ₹2.3794 | 51.72% | 78.83% |
| 5 minutes | Last price | 7,560 | ₹4.7808 | ₹4.7808 | No calls | 80.09% |
| 15 minutes | Last price | 7,350 | ₹8.0480 | ₹8.0480 | No calls | 81.74% |

MAE averages absolute price error in rupees per unit. A zero forecast change gives no directional signal. Coverage counts actual prices inside the estimated bands.

## Selection and calibration

| Stage | Dates | Use |
|---|---|---|
| Initial fit | 3–11 November 2025 | Six trading dates |
| Rolling selection | 12–14 November 2025 | Fit on all earlier dates. Compare persistence, Ridge, Huber, Random Forest and XGBoost on the next date. Select by pooled MAE, favoring persistence on ties. |
| Calibration | 26–27 October 2026 | Set the 80% interval from scaled absolute errors of the frozen winner trained through 14 November 2025. |
| Test | 28–30 October 2026 | Evaluate once with the model and intervals fixed. |
| Future bundles | After evaluation | Refit through 27 October, calibrate the new fits on 28–30 October, and allow forecasts only after 30 October. |

The gap between years and small calibration sample limit the evidence. [V2.5](../version-02/experiments/QuantLab-V2.5.ipynb) uses a larger historical period and adds option-chain data and cost sensitivity.

### Optional GPU training

Only XGBoost uses CUDA. Ridge, Huber and Random Forest train on the CPU. The notebook checks the device after a real test fit and again during training.

| Section 1 setting | Effect |
|---|---|
| `REQUESTED_DEVICE = "auto"` | Use CUDA when the probe succeeds, otherwise use CPU. |
| `REQUESTED_DEVICE = "cuda"` | Require CUDA and stop if unavailable. |
| `REQUESTED_DEVICE = "cpu"` | Run all training on CPU. |
| `BENCHMARK = False` | Skip the extra CPU comparison when using CUDA. |

The revised run timed nine XGBoost validation fits on each backend. See `results/xgboost_devices.csv` for timings. The other estimators use CPU.

## Forecast a later session

Use section 9 after running the setup and model cells. Put new data in a `version-01/incoming/` folder to keep it separate from training data. This folder is ignored by Git.

1. Supply a JSON file with a `symbol` such as `NSE:NIFTY26N0323000CE` and a `candles` array. Each candle contains `[unix_start_seconds, open, high, low, close, volume]`.
2. Include at least 21 consecutive completed one-minute candles for one contract on a date after **30 October 2026**, the cutoff for the newly calibrated bundles. The helper uses the latest date in the file.
3. In the last code cell, set `NEW_FILE` to a path such as `ROOT / "incoming" / "latest.json"` and `EXPIRY` to the verified contract expiry in `YYYY-MM-DD` format. Set `SESSION_END` to `930` for 15:30 IST or `940` for 15:40 IST, according to the session.
4. Choose `MODEL_FAMILY = "best"` for the validation winners or `"xgboost"` for the alternatives. Run the cell to see the forecast and estimated range for each horizon that fits before the close.

| Local files under `results/` | Purpose |
|---|---|
| `replay_*m.joblib` | Test-period forecasts with pre-test calibration |
| `best_*m.joblib`, `xgboost_*m.joblib` | Selected methods and XGBoost alternatives for later sessions |
| `comparison.csv`, `validation_folds.csv` | Selection scores and rolling folds |
| `holdout.csv`, `report.json` | Predictions, intervals, split dates and aggregate metrics |
| `test_dates.csv`, `test_contracts.csv`, `test_contract_dates.csv` | Price and coverage audits |

Load only trusted bundles. For persistence the saved estimator is `None` and the notebook returns the observed close directly.

## Why the selection rule changed

The [original comparison](notebook_models/comparison.csv) selected a trained algorithm even when the last price had lower validation error. This revision lets the last price win. It uses three dates for selection and two for calibration.

---

[Project home](../README.md) · [Main notebook](../hybrid/QuantLab.ipynb) · [Data guide](../version-02/docs/README.md)
