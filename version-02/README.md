# QuantLab · Five-minute forecasts

[Home](../README.md) · [Setup](../README.md#setup) · [Data and methods](docs/README.md) · [Earlier experiments](previous/README.md) · [Version 01](../version-01/README.md)

## Choose a notebook

| Goal | Open | Read the results |
|---|---|---|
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
| `results/v2.5/` | Separate price and direction bundles, date and contract scores, interval coverage, direction and hypothetical cost checks |
| `results/v2.4/` | Validation winners (`historical-model.joblib`, `replay-model.joblib`), four prediction CSVs, locked policies, threshold metrics, paired comparisons and delayed cost scenarios |
| `results/v2.3/` | Current CatBoost classifier (`direction.joblib`), validation tables, predictions, `confusion.png` and `confusion_matrices.csv` |
| `results/v2.2/` | Longer-history direction and expiry experiments, including the CSVs used for comparison in V2.3 |
| `results/v2.1/` | Five-minute premium and direction bundle (`research.joblib`) and scored forecasts |
| `results/archive/` | Earlier V2.3 snapshots in `v2.3-initial/` and `v2.3-expanded/` |
| `data/trademarkk/` | Shared public cache with spot data in `index/`, options in `options/NIFTY/` and download records in `manifests/` |
| [docs](docs/) | [Dataset and reproducibility](docs/README.md), chart snapshots and [field definitions](docs/data-request.md) |

Git ignores `data/` and `results/` inside Version 02. Each notebook verifies its own input files. Retraining replaces the corresponding results, while the archive stays untouched.
