[QuantLab](../README.md) / [Research index](../README.md#version-index) / **V2 · Archive**

# Five-minute direction forecasts

**[Open V2.7](QuantLab-V2.7.ipynb)** · [Notebook guide](#choose-a-notebook) · [Data](docs/README.md) · [Setup](../README.md#run-the-archived-studies)

On 126 later sessions, V2.7 scored **53.26%** on moving prices. The balanced rule caught more rises (46.60% versus 28.66%) while reducing overall accuracy to 52.86%. Both estimates of improvement over V2.6 include zero in their uncertainty ranges.

## Archived direction model

Open [QuantLab V2.7](QuantLab-V2.7.ipynb) and run all cells. One classifier scores the same NIFTY call five minutes ahead. Standard uses 0.50. Balanced uses the midpoint between 0.50 and the training share of rises. The notebook saves both thresholds in one model file.

## V2.7 results

| Replay | Rule | V2.6 accuracy | V2.7 accuracy | Balanced accuracy | Rises caught | Falls caught | 95% range of gain in points |
|---|---|---:|---:|---:|---:|---:|---:|
| 218 sessions | Standard | 53.42% | **53.45%** | 53.10% | 42.02% | 64.19% | -0.12 to +0.17 |
| 218 sessions | Balanced | 53.42% | **53.30%** | 53.19% | 49.74% | 56.65% | -0.31 to +0.08 |
| 126 sessions | Standard | 53.15% | **53.26%** | 52.01% | 28.66% | 75.36% | -0.16 to +0.38 |
| 126 sessions | Balanced | 53.15% | **52.86%** | 52.54% | 46.60% | 58.48% | -0.87 to +0.26 |

The 218 sessions ran from 9 September 2022 to 27 July 2023. The later 126 ran from 19 November 2025 to 27 May 2026. Both rules covered every eligible decision. Accuracy measures only moves. Balanced accuracy gives equal weight to the share of rises and falls detected.

On later dates V2.6 caught 28.27% of rises and 75.50% of falls. Always predicting a fall scored 52.68%. The optional confidence filter scored 58.81% at 17.26% coverage, compared with 57.76% for predicting a fall on the same selected moves.

These are previously examined periods. Ranges use whole expiry groups and describe variation within the sample. A range crossing zero leaves the direction of the improvement uncertain. With a one-minute delay and an assumed ₹0.10 round-trip cost, the later mean per unit was ₹-0.0894 for standard and ₹-0.1484 for balanced. No actual fills or quotes were observed.

![Matched accuracy differences and later rise and fall recall for V2.7](docs/figures/v27-direction.png)

### Changes since V2.6

- Eight additional inputs measure price discrepancies across strikes and between the call, put and underlying. On 163,722 validation moves, standard accuracy rose from 53.70% to 53.93%. A smaller alternative reached 53.72% and was dropped.
- Balanced selection measures both directions in each chronological fold. Two additional blocks check the final 55-expiry training schedule. Neither block changes the chosen rule.
- Input checks sort interleaved strikes and reject duplicate keys and missing time slots. Preserve empty rows for unavailable candles. The noon example checks predictions against the replay without requiring future bars.
- Scores now include the always-fall comparison on identical selective calls, separate expiry-day results, and observed rise frequencies by score range. The reload check covers scores and both decisions plus skips.
- Section 10 prints overall accuracy, precision, recall, F1 and confusion matrices. It writes `overall_metrics.csv`, `class_metrics.csv` and `confusion_matrices.csv`.

## V2.6 reference

[QuantLab V2.6](QuantLab-V2.6.ipynb) uses one CPU CatBoost classifier for the five-minute direction of a NIFTY call premium. It uses 26 features instead of 38. The notebook keeps model training separate from the older price regressions, saves only the final fit, and checks it after loading.

## Results on matched observations

| Test dates | Sessions | Moving outcomes | Frozen V2.5 | Rolling V2.6 | Difference in percentage points | 95% resampling range |
|---|---:|---:|---:|---:|---:|---:|
| 9 Sep 2022 to 27 Jul 2023 | 218 | 375,151 | 53.31% | **53.42%** | +0.11 | −0.20 to +0.41 |
| 19 Nov 2025 to 27 May 2026 | 126 | 217,744 | 52.61% | **53.15%** | +0.54 | −0.28 to +1.37 |

**The gains are small and uncertain.** V2.6 used more recent training observations. Both ranges include zero, and the update schedule was explored on previously reviewed dates. The later model detected 75.50% of falls but only 28.27% of rises, down from 45.83% of rises with V2.5. Its higher accuracy came with a stronger bias toward predicting declines.

On the later dates, always calling a fall scored **52.68%**. Restricting calls to higher confidence gave **58.69%** accuracy on moves at **17.44%** coverage. Always calling a fall on those same selected moves scored **58.08%**. The filter mostly found situations where declines were already more common.

A delayed entry with an illustrative ₹0.10 round-trip cost produced a mean change of −₹0.0083 per unit on the first replay and −₹0.1427 on the later replay. Trading costs and fills were not observed.

![The estimated accuracy change spans zero in both tests. The classifier catches more falls than rises.](docs/figures/v26-direction.png)

### What changed

- **Data quality.** Each expiry contributes at most seven calendar days. Deduplicate candles, drop conflicts, preserve gaps, align spot and puts to the completed minute and pass missing features to CatBoost. Stale open interest is excluded.
- **Inputs.** A 16-input core tracks price, time and movements at nearby strikes. Ten more inputs describe time value, relative price changes and spot position. An exploratory volume variant had no advantage in rolling validation. The final notebook compares only the core and the expanded set.
- **Validation.** Compare against the training majority across four chronological folds. Require at least 40% validation recall on each side for a learned model. This is an experimental choice. It cannot ensure recall on later dates.
- **Retraining.** Before each five-expiry block, fit on the preceding 55 expiry groups. Reuse labels only after their expiry group ends. The comparison measures the whole procedure against V2.5 frozen at 30 June 2022. It does not isolate which change caused the difference.
- **Execution check.** A decision at time t uses completed candles. Accuracy depends on the price five minutes later. The cost example uses separate closes at t+1 and t+6 and counts missing entries and exits. Neither replay had a complete execution pair with a missing t+5 price on the sampled grid. No real quotes or fills were available.

**Next test.** Fix the update schedule and evaluate on new, later expiries with timestamped bid and ask sizes. Track both rise and fall recall, the share of eligible rows receiving a call, and price changes after realistic costs. See the [data request](docs/data-request.md).

## Choose a notebook

| Goal | Open | Read the results |
|---|---|---|
| Predict a five-minute move | [V2.7 · Current classifier](QuantLab-V2.7.ipynb) | [Matched comparison](#v27-results) |
| Reproduce the previous comparison | [V2.6 · Reference classifier](QuantLab-V2.6.ipynb) | [Matched comparison](#results-on-matched-observations) |
| Compare price forecasts with persistence | [V2.5 · Latest price study](experiments/QuantLab-V2.5.ipynb) | [Price, coverage and costs](experiments/README.md#v25-price-study) |
| Compare classifiers and understand errors | [V2.3 · Reference model](QuantLab-V2.3.ipynb) | [Validation and confusion matrices](#v23-direction-comparison) |
| Check the 90% accuracy target | [V2.4 · Direction study](experiments/QuantLab-V2.4.ipynb) | [Accuracy and coverage](experiments/README.md#v24-accuracy-test) |
| Test longer training histories | [V2.2](previous/QuantLab-V2.2.ipynb) | [Training history](previous/README.md#v22-results) |
| Predict prices in rupees | [V2.1](previous/QuantLab-V2.1.ipynb) | [Forecast errors](previous/README.md#v21-results) |

Install the [shared requirements](../notebook-requirements.txt) once and choose **Restart Kernel and Run All Cells**. V2.3 trains on 395 dates for the 2026 replay. Start with its [pandas examples](docs/README.md#learn-the-data-in-v23) to inspect the training table. For optional XGBoost GPU training in V2.1–V2.3, set `DEVICE = 'cuda'` in section 1 on a compatible NVIDIA system. The published comparisons use CPU.

## V2.4 accuracy test

V2.4 scored 53.49% on moving prices over 103 additional historical dates. The advantage over V2.3 varied across periods, so V2.3 remains the reference. The [experiment report](experiments/README.md#v24-accuracy-test) explains how the score changes when a model skips uncertain predictions.

## V2.3 direction comparison

**CatBoost is the leading research candidate for overall five-minute direction.** Its advantage over the training majority was 0.52 percentage points. The logistic and XGBoost blend finished 0.04 points behind CatBoost. Logistic regression had the highest balanced accuracy and caught more rises. If detecting rises is the priority, use that as the selection criterion in a fresh test.

The expanded study uses 11 chronological validation windows instead of the original three. Each window holds out the next four expiries and trains on earlier sessions only. This covers 357,421 moving outcomes across 207 dates from 9 May 2025 to 13 April 2026. The selection rule requires beating the training majority in at least six windows, higher pooled accuracy than the majority and balanced accuracy above 50%. The highest pooled accuracy among eligible methods wins.

| Method | Validation | Balanced | Rise recall | Windows ahead | 20 days | Later 4 days |
|---|---:|---:|---:|---:|---:|---:|
| CatBoost | 53.09% | 51.49% | 20.22% | 8/11 | 53.57% | 56.37% |
| Logistic + XGBoost | 53.06% | 51.68% | 24.87% | 9/11 | 53.70% | 56.03% |
| Three-tree blend | 53.03% | 51.39% | 19.41% | 7/11 | 53.65% | 56.11% |
| PCA logistic + XGBoost | 53.02% | 51.65% | 24.85% | 9/11 | 53.29% | 55.35% |
| LightGBM | 52.98% | 51.40% | 20.57% | 7/11 | 53.88% | 56.19% |
| K-means + logistic | 52.96% | 51.86% | 30.45% | 8/11 | 53.16% | 55.99% |
| XGBoost | 52.95% | 51.24% | 17.99% | 7/11 | 53.55% | 56.12% |
| Logistic | 52.92% | 51.88% | 31.73% | 8/11 | 53.02% | 54.91% |
| PCA + logistic | 52.89% | 51.83% | 31.13% | 7/11 | 52.52% | 54.03% |
| AdaBoost | 52.57% | 50.00% | 0.00% | 0/11 | 52.99% | 52.05% |
| Training majority | 52.57% | 50.00% | 0.00% | 0/11 | 52.99% | 52.05% |

The first three percentages cover validation. Windows ahead counts how often the method beat the majority. The last two percentages cover the same 34,589 moves from 21 April to 19 May 2026 and 6,789 moves from 20, 21, 22 and 27 May used in earlier comparisons. The notebook reports unchanged prices separately. All replay dates have been examined before. LightGBM led the longer replay and CatBoost led the shorter one. This does not establish a durable trading advantage.

For each of 5,000 resamples, the study draws 44 whole expiry groups with replacement, giving each group equal weight. CatBoost averaged a gain of 0.49 percentage points over the majority on this measure, with a descriptive range of +0.05 to +0.96 points. This comparison does not adjust for choosing among multiple models and nearby groups can share market conditions. Check the saved model on genuinely later dates before making a stronger claim.

PCA retained 15 components accounting for 95.95% of input variation in the final fit. That percentage measures the inputs, not accuracy. PCA did not improve pooled accuracy over either the plain logistic model or its XGBoost blend.

### Confusion matrices and clustering

In section 6, set `SHOW = 'LightGBM'` or `SHOW = 'CatBoost'` to inspect a different classifier after training. The default `SHOW = winner` displays the validation choice. The matrix rows show actual direction and the columns show predicted direction. Each percentage uses its row total. The CSV `results/v2.3/confusion_matrices.csv` includes counts for each model on both periods.

![CatBoost detected 20.0% of rises and 83.4% of falls on the 20-day replay, then 30.3% of rises and 80.4% of falls on four later dates.](docs/figures/v23-confusion.png)

CatBoost misses most rises. AdaBoost with 30 stumps predicted only falls at the 50% cutoff. Its 52.99% accuracy matches the majority rule. LightGBM led the longer replay and CatBoost led the shorter one. Both require testing on new periods.

- **K-means** adds distances to six training-only cluster centers to logistic regression. It improved moving accuracy by 0.14 percentage points on the 20-day replay and 1.08 on the four later dates, and gained only 0.04 points in pooled validation. Keep it exploratory.
- **t-SNE** in section 9 is an optional view of 2,000 training examples. Cluster groups appear in the left plot while future directions overlap in the right plot. No t-SNE coordinates are used for prediction.

<details>
<summary>Implementation and reproducibility notes</summary>


- V2.2 was fitting the original classifier a second time for the four-date comparison. It now reuses the existing fit. The prediction helper accepts the reduced input set for the original classifier. A duplicate prefix check and redundant imports were removed. All four saved prediction CSVs matched in an isolated rerun.
- V2.3 uses a single feature builder and 22 inputs instead of 39. It adds intraminute put candle shape, trains seven classifiers once per window and reuses their scores for three blends. A separate diagnostic tests more weight on recent sessions.
- V2.3 uses the same verified cache as V2.2. If V2.2 prediction CSVs are present, the notebook checks the contracts, minutes and prices before comparing predictions. The 11-window run writes the selected research model, validation scores, windows, per-expiry accuracy, replay predictions and confusion matrices to `results/v2.3/`. These are replaced on rerun. Earlier models remain separate.

</details>

## Where to find files

Paths below start in `version-02/`. You can run the notebooks from their own folder or the repository root.

| Folder | Contents |
|---|---|
| `results/v2.7/` | `direction_5m.joblib`, folds, validation, thresholds, predictions, matched scores, expiry-day breakdowns, reliability, costs, chart, overall and per-class metrics and confusion matrices |
| `results/v2.6/` | `direction_5m.joblib`, training audits, validation scores, historical and recent predictions, daily counts, paired comparisons, cost checks and `comparison.png` |
| `results/v2.5/` | Separate price and direction bundles, date and contract scores, interval coverage, direction and hypothetical cost checks |
| `results/v2.4/` | Validation winners (`historical-model.joblib`, `replay-model.joblib`), four prediction CSVs, locked policies, threshold metrics, paired comparisons and delayed cost scenarios |
| `results/v2.3/` | V2.3 CatBoost classifier (`direction.joblib`), validation tables, predictions, `confusion.png` and `confusion_matrices.csv` |
| `results/v2.2/` | Longer-history direction and expiry experiments, including the CSVs used for comparison in V2.3 |
| `results/v2.1/` | Five-minute premium and direction bundle (`research.joblib`) and scored forecasts |
| `results/archive/` | Earlier V2.3 snapshots in `v2.3-initial/` and `v2.3-expanded/` |
| `data/trademarkk/` | Shared public cache with spot data in `index/`, options in `options/NIFTY/` and download records in `manifests/` |
| [docs](docs/) | [Dataset and reproducibility](docs/README.md), chart snapshots and [field definitions](docs/data-request.md) |

Git ignores `data/` and `results/` inside Version 02. Each notebook verifies its own input files. Retraining replaces the corresponding results, while the archive stays untouched.

---

[Project home](../README.md) · [Main notebook](../version-04/QuantLab-V4.ipynb) · [Data guide](../version-02/docs/README.md)
