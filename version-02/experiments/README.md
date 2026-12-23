[QuantLab](../../README.md) / [Research index](../../README.md#version-index) / **V2.4–2.5 · Archive**

# Price error and selective accuracy

**[Open V2.5](QuantLab-V2.5.ipynb)** · [Open V2.4](QuantLab-V2.4.ipynb) · [Results](#before-and-after) · [Setup](../../README.md#run-the-archived-studies)

Choose **V2.5** to compare price forecasts with a dedicated direction classifier. Choose **V2.4** to see how confidence thresholds change the share of predictions made. For the later five-minute benchmark, see [V2.7](../README.md).

## V2.5 price study

[Open the V2.5 notebook](QuantLab-V2.5.ipynb) to train and compare one-, five- and fifteen-minute forecasts. The first 168 dates initialize training, 95 dates provide four rolling validation folds, 47 calibrate intervals and 218 test the frozen settings. Data come from the [public archive](../docs/README.md#dataset-and-reproducibility). Each validation fold keeps all strikes of an expiry together.

Price selection uses average daily absolute error. The new input set adds 12 measures of relative price moves, activity and candle shape. For direction the notebook compares a dedicated classifier with the sign of the best trained price forecast using validation accuracy on moving prices. Both methods predict every eligible row.

**Evaluation note.** The V2.5 trading example requires the price target to be present even though the delayed entry and exit use different minutes. V2.6 separates those eligibility checks. V2.5 can also use an older open-interest observation when a strike leaves the opening band. V2.6 omits this input and selects direction independently of price error.

## Before and after

On the same 218 sessions from 9 September 2022 to 27 July 2023, rolling validation selected the expanded CatBoost regressor for price and the separate CatBoost classifier for direction at all three horizons. The earlier V2.5 run used the sign of its price forecast. All 1,134,200 contract, minute and horizon combinations match the earlier run.

| Horizon | Previous direction | Revised direction | Previous daily MAE | Revised daily MAE | Last-price MAE | 80% coverage |
|---|---:|---:|---:|---:|---:|---:|
| 1 minute | 52.48% | **52.88%** | ₹1.6639 | ₹1.6636 | ₹1.6674 | 80.20% |
| 5 minutes | 53.20% | **53.31%** | ₹3.6476 | ₹3.6473 | ₹3.6541 | 80.27% |
| 15 minutes | 52.95% | **53.65%** | ₹6.3955 | ₹6.3838 | ₹6.4024 | 79.99% |

**How much changed at five minutes?** The classifier got 420 more of the 375,151 moving outcomes right, improving on 110 of 218 dates. Counting unchanged prices as misses gives 52.60% across all 380,245 rows. It identified 42.12% of rises and 63.83% of falls.

The observed improvement is small. In a paired check against the original saved forecasts, resampling whole expiry groups 5,000 times gave a 95% range of −0.06 to +0.28 percentage points for the five-minute accuracy change. This includes zero. The previous and revised models were evaluated on the same historical period, so a later unseen test is still needed.

With a one-minute entry delay, the average five-minute signed price change was +₹0.0802 per unit before costs and −₹0.0198 after an illustrative ₹0.10 round trip. The data lack executable quotes.

![Error relative to persistence and coverage for three horizons.](../docs/figures/v25-price.png)

The left chart shows 95% ranges for daily MAE differences against persistence from 3,000 draws of expiry groups. The right chart compares observed interval coverage with the 80% target.

| Local files under `version-02/results/v2.5/` | Contents |
|---|---|
| `selected_*m.joblib`, `direction_*m.joblib` | Separate price and direction models, feature lists and cutoffs |
| `validation_dates.csv`, `validation_contract_dates.csv`, `validation_direction.csv` | Rolling price and direction scores |
| `price.csv`, `predictions.parquet` | Test summaries and individual forecasts. Use `signal` for the selected direction and `side` for the price model's sign on trained rows. |
| `test_dates.csv`, `test_contracts.csv`, `test_contract_dates.csv` | Price and coverage audits |
| `regimes.csv`, `expiry_resampling.csv` | Results by realized spot range and resampled MAE differences |
| `direction.csv`, `cost_scenarios.csv` | Directional accuracy and delayed execution examples for the selected signal |

## V2.4 accuracy test

[Open the direction study](QuantLab-V2.4.ipynb)

**Can a model call the next five-minute move correctly more than 90% of the time?** This experiment compares the 22-input V2.3 CatBoost model with two alternatives. One adds 14 inputs. The other also learns to recognize unchanged prices. All three must choose rise or fall on every eligible row for the main comparison.

**The 90% target was missed.** The models predicted up or down for every eligible row. The V2.3 and selected V2.4 scores exclude unchanged outcomes. The final column counts them as misses.

| Test period | Sessions | Forecasts | V2.3 | Selected V2.4 | V2.4 including flats |
|---|---:|---:|---:|---:|---:|
| Mar 1 to Aug 1, 2024 | 103 | 176,723 | 53.25% | 53.49% | 53.03% |
| Apr 21 to May 19, 2026 | 20 | 34,900 | 53.57% | 53.56% | 53.09% |
| May 20 to 27, 2026 | 4 | 6,815 | 56.37% | 56.39% | 56.17% |
| July 1 to 2, 2026 | 2 | 3,490 | 52.10% | 52.16% | 51.95% |

The 36-input binary model won validation for 2024. It beat V2.3 in 11 of 22 test expiries and lost in the other 11. The model trained on falls, flats and rises won validation for the 2026 replay. Neither showed a consistent improvement. V2.3 remains the reference.

### Corrected recall and later check

**Recall counts every actual move of that class.** At the exploratory 0.70 cutoff in 2024, the model got 143 of its 151 calls right (94.70%). It called only falls. It caught **143 of 89,903 falls (0.159% recall)** and **0 of 85,303 rises (0% recall)**. The old fall statistic of 100% described only the 143 actual falls it chose to call. The corrected export includes both measures and the counts.

Both validation periods chose **0.55** under a minimum of 10% validation coverage and calls in at least four of eight expiry groups. Coverage can fall below that level on later dates. This threshold is separate from the historical 0.70 diagnostic.

| Period at locked cutoff | Calls | Coverage | Strict accuracy | Rise recall | Fall recall |
|---|---:|---:|---:|---:|---:|
| Mar–Aug 2024 | 55,060 | 31.16% | 57.65% | 10.67% | 25.18% |
| Apr 21–May 19, 2026 | 5,224 | 14.97% | 58.00% | 0.20% | 16.35% |
| May 20–27, 2026 | 202 | 2.96% | 62.87% | 0.12% | 3.48% |
| July 1–2, 2026 | 47 | 1.35% | 48.94% | 0.64% | 0.68% |

**July was first evaluated in this audit.** The full-coverage model got 52.16% of moving prices right, compared with 50.81% for the training majority. At the locked cutoff it got 23 of 47 calls right. Only one expiry was available. These dates are now reviewed and cannot serve as a fresh test again.

Holding model settings fixed, adding the 14 extra inputs changed moving accuracy by +0.18 percentage points across 22 historical expiries. The paired 95% resampling range was −0.03 to +0.39 points. The change was +0.27 points in the 20-session replay, −0.12 in later May and +0.60 in July. The evidence remains mixed, so V2.3 stays the reference.

### Historical threshold diagnostics

The 0.70 cutoff was inspected after seeing the older results. It got 309 of 390 calls right in the April–May replay and produced no signals in the four later May sessions. The 0.80 cutoff left just 18 replay calls with 17 correct. Always predicting a decline matched the model on those subsets. July is excluded from threshold sweeps.

![The share of retained rows falls sharply as the minimum model score increases. The 2026 replay reaches 94.44% on just 18 calls.](../docs/figures/v24-coverage.png)

The chart uses the validation winner for each period. A line stops when no predictions qualify. The two winning models calculate their scores differently, so compare thresholds within each period.

## Reproduce the comparison

The 53 additional expiry files span August 3, 2023 through August 1, 2024. Their first trading date is July 28, 2023. The historical model used 23 expiry groups for initial fitting and eight for validation, then refit on all 31. It evaluated the next 22. For the 2026 comparison we kept the original 688,860 training rows and checked the V2.3 probabilities against both saved files.

1. Follow the [shared setup](../../README.md#run-the-archived-studies) and open [QuantLab-V2.4.ipynb](QuantLab-V2.4.ipynb). Select **Restart Kernel and Run All Cells**. No earlier run is required.
2. The notebook verifies 145 option files and one spot file from the [shared dataset](../docs/README.md#dataset-and-reproducibility). It trains on CPU and checks the predictions after reloading each selected model.
3. Inspect section 6 for score thresholds and section 7 for the comparison by expiry. If earlier V2.3 predictions are present, section 5 checks the control against them.

| Local file under `version-02/results/v2.4/` | Contents |
|---|---|
| `historical-model.joblib`, `replay-model.joblib` | Fitted validation winners for each training period |
| `historical.csv`, `replay.csv`, `later.csv`, `july.csv` | Individual forecasts, actual prices and model scores |
| `*-policy.json`, `*-validation.csv` | Locked model and score cutoff, plus validation results |
| `thresholds.csv`, `coverage.png` | Total recall, class counts, coverage, selected accuracy and historical chart |
| `by_day.csv`, `by_expiry.csv`, `paired.csv` | Paired comparisons with the majority, V2.3 and a matched 22-input control |
| `delayed_costs.csv` | One-minute entry delay with a five-minute hold and hypothetical costs of ₹0.10 and ₹0.50 per unit |

The chart on this page is a snapshot of the saved run. Retraining replaces the local output files.

---

[Project home](../../README.md) · [Main notebook](../../hybrid/QuantLab.ipynb) · [Data guide](../../version-02/docs/README.md)
