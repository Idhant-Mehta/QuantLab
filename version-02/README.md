# QuantLab Version 02 | Five-minute forecasts

[Project setup](../README.md#setup) · [Version 01](../version-01/README.md) · [Dataset on Hugging Face](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m)

## Which notebook should I open?

**[QuantLab-V2.4.ipynb](experiments/QuantLab-V2.4.ipynb)** tests whether five-minute direction accuracy exceeds 90%. Open the saved output or choose **Restart Kernel and Run All Cells**. This CPU experiment verifies 144 expiry files and one spot file (513.4 MB). It runs independently and keeps the V2.3 model intact.

**[QuantLab-V2.3.ipynb](QuantLab-V2.3.ipynb)** compares direction models. Install the [updated requirements](../notebook-requirements.txt) for CatBoost and LightGBM, then choose **Run All** from the repository root or this directory. The notebook trains on 395 dates and compares the models on the same five-minute moves. Set `DEVICE = 'cuda'` in section 1 for XGBoost on a compatible NVIDIA GPU. The reported results use CPU.

**[QuantLab-V2.2.ipynb](previous/QuantLab-V2.2.ipynb)** tests longer training histories. It checks duplicate minutes, trains the candidates and scores all eligible five-minute forecasts. The notebook also reloads the saved direction model to verify its predictions.

**[QuantLab-V2.1.ipynb](previous/QuantLab-V2.1.ipynb)** is the five-minute premium model. It audits the data, selects the models, compares two test periods and runs a saved-model example at noon IST. Both V2.1 and V2.2 run independently. The recorded runs use CPU. To request GPU training for XGBoost, set `DEVICE = 'cuda'` in section 1. The linear models always use CPU.

**[QuantLab-V2-External.ipynb](previous/QuantLab-V2-External.ipynb)** is the original market-data comparison. A Huber regression forecasts the premium. A separate logistic regression predicts the direction of a price change.

**[QuantLab-V2.ipynb](previous/QuantLab-V2.ipynb)** is the earlier pilot. It tests nearby call strikes on the original five validation dates and checks its baseline against the [Version 01 validation export](../version-01/notebook_models/validation_folds.csv). It uses the [original JSON files](../version-01/data/) and runs offline.

The two earlier notebooks train on CPU. Save the notebooks after a run to keep updated outputs. Version 01 models remain untouched.

## Where to find files

Paths below start in `version-02/`. V2.3 sits beside this README and V2.4 is under [experiments](experiments/). You can run the [earlier notebooks](previous/) directly in their own folder or from the repository root.

| Folder | Contents |
|---|---|
| `results/v2.4/` | Validation winners (`historical-model.joblib`, `replay-model.joblib`), three prediction CSVs, `thresholds.csv` and `coverage.png` |
| `results/v2.3/` | Current CatBoost classifier (`direction.joblib`), validation tables, predictions, `confusion.png` and `confusion_matrices.csv` |
| `results/v2.2/` | Longer-history direction and expiry experiments, including the CSVs used for comparison in V2.3 |
| `results/v2.1/` | Five-minute premium and direction bundle (`research.joblib`) and scored forecasts |
| `results/archive/` | Earlier V2.3 snapshots in `v2.3-initial/` and `v2.3-expanded/` |
| `data/trademarkk/` | Shared public cache with spot data in `index/`, options in `options/NIFTY/` and download records in `manifests/` |
| [docs](docs/) | [Data request and field definitions](docs/data-request.md) |

Git ignores `data/` and `results/` inside Version 02. Each notebook verifies its own input files. Retraining replaces the corresponding results, while the archive stays untouched.

## Learn the data in V2.3

Start at section 1A. Run the setup cells first, then use **Shift+Enter** to run each example. In `import pandas as pd`, `pd` is the library nickname. In `df.head()`, `df` is the table you want to inspect. The [pandas introduction](https://pandas.pydata.org/docs/user_guide/10min.html) is a useful companion.

| What you want to know | Command to try |
|---|---|
| What does a one-minute candle look like? | `bars.head()`, `bars.tail(3)` |
| How big is the table? | `df.shape`, `df.size` |
| Which columns are numbers or dates? | `df.columns`, `train.dtypes`, `train.info()` |
| What is a typical value? | `train.describe().T`, `train['close'].median()` |
| Are records missing or repeated? | `train.isna().sum()`, `train.duplicated(KEY + ['minute']).sum()` |
| How many rises and falls are there? | `train['move'].value_counts()` |
| How do the groups compare? | `train.groupby('expires_today')['close'].median()` |

On 10 March 2025, the 22,550 call in the example closed at ₹135.55 at 09:16 IST and ₹139.85 at 09:21. The difference was +₹4.30, so its five-minute label is +1. The example illustrates the calculation. Model predictions start only after the required history has accumulated.

### What the research supports

- [McElfresh et al., NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/f06d5ebd4ff40b40dd97e30cee632123-Abstract.html) compared 19 algorithms on 176 tabular datasets. Performance often depended on the dataset and tuning. This supports comparing linear models and boosted trees locally before investing in neural networks.
- [Bali et al., Review of Financial Studies 2023](https://academic.oup.com/rfs/article/36/9/3548/7056660) found predictive value in nonlinear combinations of equity-option and underlying-stock characteristics. Their target differs from a five-minute move in a NIFTY call. The paper motivates the paired market features and cannot establish a winning model here.
- [Research on order imbalance at the NSE](https://www.sciencedirect.com/science/article/pii/S1544612320316779) found a short-lived relationship with returns in active stocks. A useful next experiment would add time-stamped bid and ask sizes for options, then measure the effect on the same dates. The existing candle data cannot reproduce that order-book analysis.

## V2.4 accuracy test

**The 90% target was missed.** The models predicted up or down for every eligible row. Accuracy below excludes unchanged prices. The last column counts unchanged prices as misses.

| Test period | Sessions | Forecasts | V2.3 | Selected V2.4 | V2.4 including flats |
|---|---:|---:|---:|---:|---:|
| Mar 1 to Aug 1, 2024 | 103 | 176,723 | 53.25% | 53.49% | 53.03% |
| Apr 21 to May 19, 2026 | 20 | 34,900 | 53.57% | 53.56% | 53.09% |
| May 20 to 27, 2026 | 4 | 6,815 | 56.37% | 56.39% | 56.17% |

The 36-input binary model won validation for 2024. It beat V2.3 in 11 of 22 test expiries and lost in the other 11. The model trained on falls, flats and rises won validation for the 2026 replay. Neither showed a consistent improvement. V2.3 remains the reference.

**Why some scores exceed 90%.** At a 0.70 cutoff the three-outcome model got 143 of 151 calls right in 2024 (94.70%). All 151 were predictions of declines on expiry day, covering 0.085% of rows. The same rule got 309 of 390 right in the 2026 replay (79.23%) and made zero calls in the final four sessions. Raising the cutoff to 0.80 left just 18 replay calls, with 17 correct. Always predicting a decline on these selected rows matched the model.

The 53 additional expiry files span August 3, 2023 through August 1, 2024. Their first trading date is July 28, 2023. The historical model used 23 expiry groups for initial fitting and eight for validation, then refit on all 31. It evaluated the next 22. For the 2026 comparison we kept the original 688,860 training rows and checked the V2.3 probabilities against both saved files.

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

| Actual direction on the 20-day replay | Predicted fall | Predicted rise |
|---|---:|---:|
| Fall | 15,285 (83.4%) | 3,044 (16.6%) |
| Rise | 13,015 (80.0%) | 3,245 (20.0%) |

CatBoost misses most rises. AdaBoost with 30 stumps predicted only falls at the 50% cutoff. Its 52.99% accuracy matches the majority rule. LightGBM led the longer replay and CatBoost led the shorter one. Both require testing on new periods.

- **K-means** adds distances to six training-only cluster centers to logistic regression. It improved moving accuracy by 0.14 percentage points on the 20-day replay and 1.08 on the four later dates, and gained only 0.04 points in pooled validation. Keep it exploratory.
- **t-SNE** in section 9 is an optional view of 2,000 training examples. Cluster groups appear in the left plot while future directions overlap in the right plot. No t-SNE coordinates are used for prediction.

### Code review

- V2.2 was fitting the original classifier a second time for the four-date comparison. It now reuses the existing fit. The prediction helper accepts the reduced input set for the original classifier. A duplicate prefix check and redundant imports were removed. All four saved prediction CSVs matched in an isolated rerun.
- V2.3 uses a single feature builder and 22 inputs instead of 39. It adds intraminute put candle shape, trains seven classifiers once per window and reuses their scores for three blends. A separate diagnostic tests more weight on recent sessions.
- V2.3 uses the same verified cache as V2.2. If V2.2 prediction CSVs are present, the notebook checks the contracts, minutes and prices before comparing predictions. The 11-window run writes the selected research model, validation scores, windows, per-expiry accuracy, replay predictions and confusion matrices to `results/v2.3/`. These are replaced on rerun. Earlier models remain separate.

## V2.2 data and training

The [public NIFTY options archive](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY) supplied 31 additional expiry files, about 127 MB. The notebook verifies 89 expiry files plus the index file. It removes 68,625 repeated OHLCV records across seven of the new expiry files. No conflicting duplicates remained in the selected bars.

| Sample | Matched dates | Eligible five-minute rows |
|---|---:|---:|
| Added history from August 2024 through 6 March 2025 | 149 | 259,951 |
| March to October 2025 | 148 | 257,899 |
| November 2025 to May 2026 | 122 | 212,890 |
| Total | 419 | 730,740 |

The total includes training, validation and testing. The 2026 replay trains on 395 dates through 13 April 2026. This combines the original 98 dates with the 148 earlier dates already available in V2.1 and 149 newly added dates. Earlier outcomes can enter later training once they are known. Each test separates its expiry groups from training. The notebook checks the original V2.1 scores on identical rows. The new window is an earlier historical check, while both replays revisit known dates.

The model makes a prediction for every eligible row. The main score excludes unchanged outcomes after prediction, matching the earlier moving-only comparison. The notebook also reports accuracy counting flat prices as non-rises, rise and fall recall, balanced accuracy and the effect of delayed inputs. The selected direction model and CSVs stay in `version-02/results/v2.2/`. Rerunning replaces these files. The V2.1 price model stays intact.

## V2.2 results

| Five-minute test | Moving outcomes | Original XGBoost | Same XGBoost with more history | Validation selection |
|---|---:|---:|---:|---:|
| 10 Jan to 6 Mar 2025 | 69,222 | 52.47% | Same training window | 53.17% |
| 3 Sep to 14 Oct 2025 | 48,044 | 52.58% | 51.94% | 51.94% |
| 21 Apr to 19 May 2026 | 34,589 | 53.77% | 53.75% | 53.65% |

The first row compares methods trained on the same 109 earlier dates. In the later rows, the longer training history alone reduced moving accuracy. The blend of logistic regression and XGBoost caught 20.14% of rises in the 2026 replay versus 17.01% for V2.1, but correctly identified fewer falls. Keep V2.1 as the accuracy reference. The V2.2 files are experimental.

### Later check on four May sessions

Section 8 uses two additional expiry files (about 6 MB beyond the main 334 MB) to check 20, 21, 22 and 27 May 2026. No model trained on these dates. One session was partial, three other option dates lacked opening spot matches and none of the four dates was an expiry day. Across 6,789 moves, V2.1 scored **54.50%**, the same XGBoost model with more history scored **55.60%**, and the validation-selected blend scored **56.34%**. The blend detected 33.30% of rises and 77.56% of falls. The exploratory method that trained separate models for expiry days scored 55.13%.

These four sessions show a gain for the blend, but both longer replays favored V2.1. Do not treat the four-day result as an expected future accuracy. See `later.csv` for all 6,815 predictions including 26 unchanged outcomes.

## V2.1 results

The three expanding validation windows ended on 10 July, 7 August and 2 September 2025. Each held out four whole expiries. The price and probability models were selected separately. Huber kept the lowest validation price error, while XGBoost had the lowest Brier score for a rise. The Brier score averages squared probability errors, so lower is better.

| Measure | Separate historical test | Original V2 replay |
|---|---:|---:|
| Test dates | 3 Sep to 14 Oct 2025 | 21 Apr to 19 May 2026 |
| Sessions / expiries | 28 / 6 | 20 / 5 |
| Forecasts including unchanged prices | 48,615 | 34,900 |
| Current-price MAE | ₹4.1807 | ₹6.8113 |
| Huber MAE | ₹4.1703 | ₹6.8035 |
| Original logistic Brier | 0.24765 | 0.24732 |
| XGBoost Brier | 0.24644 | 0.24569 |
| Always predict no rise | 51.65% | 53.41% |
| Original classifier accuracy on all rows | 52.66% | 53.79% |
| XGBoost accuracy on all rows | 53.05% | 54.15% |
| XGBoost balanced accuracy | 51.92% | 51.78% |
| XGBoost share of rises detected | 17.49% | 17.01% |
| Empirical 80% range coverage | 79.08% | 79.52% |

### What the audit found

- **The classifier misses most rises.** At a 50% cutoff it mostly predicts no rise. Counting unchanged prices as non-rises changes the denominator from the original experiment. On the same 34,589 moving prices in the replay, XGBoost scored 53.77% versus 53.45% for logistic regression.
- **The cutoff matters.** An exploratory cutoff equal to the training rise frequency (46.95%) caught 61.76% of historical rises, but non-rise recall fell from 86.34% to 45.33%. This diagnostic was added after reviewing the first run. The default stays at 50% pending a fresh test.
- **Price gains are uncertain.** The historical improvement was about one paisa per forecast. The interval from resampling whole expiries includes zero. The earliest time band, 09:37 to 10:30 IST, had the largest mean miss at ₹4.94. The new classifier's probability gains were larger on expiry day.
- **Missing data matter.** The March–October grid had 174 missing or rejected call slots, 224 put slots and 270 spot slots across the five strikes. One option date lacked a matching opening spot value. The notebook checks exact targets, removes rows without required inputs, tests truncated histories and repeats the comparison with delayed external features.
- **The evidence is historical.** The separate test uses previously unused earlier data. The original 20 days were already reviewed, and June 2026 options coverage was incomplete. These experiments cannot establish live trading performance. Test with newer quotes, spreads and fees before considering use beyond research.

Each run replaces `research.joblib`, `historical.csv` and `replay.csv` in the ignored `version-02/results/v2.1/` folder. The saved bundle is trained through **13 April 2026**. Section 8 reloads it and checks the five-strike example against the batch output. Only load trusted model files.

## Dataset and reproducibility

The external data notebooks use [TradeMarkk's India Index & Options 1-minute OHLC](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The publisher specifies educational use only and warns that some strikes have incomplete coverage. Obtain properly licensed data before any commercial use.

V2.1 verifies 58 option files and one index file (207.3 MB in total). It uses 32 earlier expiries from March to October 2025 plus the original 26 modelling expiries. Cached files are shared. The following details describe the original external experiment.

- **Source files** come from a [fixed snapshot](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5). The notebook reads one [NIFTY spot file](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/blob/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/index/NIFTY.parquet) and 28 [option expiry files](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY).
- **Local storage** is `version-02/data/trademarkk/`. The first run downloads about 100 MB and verifies SHA-256 checksums. Later runs reuse verified files offline. The cache stays out of Git.
- **Feed comparison** uses two November 2025 expiry files. All 10,125 overlapping timestamps matched the original feed, but only 62.2% of closes were identical. The experiment keeps the two price histories separate.
- **Training and testing** use the remaining 26 expiries. Each day starts with five fixed strikes around the first completed spot bar. The notebook matches calls and puts by minute, strike and expiry. It leaves missing data unfilled and tests a one-minute delay in external inputs.

## Five-minute results

The experiment covers 122 sessions from 19 November 2025 to 19 May 2026. It trains on 98 sessions, excludes four earlier sessions that share a test expiry, and tests on 20 sessions from 21 April to 19 May 2026.

| Inputs | Mean absolute price error | Direction accuracy | Balanced accuracy |
|---|---:|---:|---:|
| Current price and majority direction | ₹6.8113 | 52.99% | 50.00% |
| 11 days of calls | ₹6.8202 | 53.01% | 52.19% |
| 98 days of calls | ₹6.8035 | 53.45% | 51.63% |
| Calls and spot | ₹6.8163 | 52.77% | 51.03% |
| Calls, spot and puts | ₹6.8158 | 52.76% | 51.03% |
| Spot and puts delayed one minute | ₹6.8167 | 52.81% | 51.13% |

Price error covers 34,900 forecasts. Direction accuracy excludes 311 unchanged prices. Balanced accuracy gives equal weight to up and down moves. The majority baseline always predicted a decline.

The longer call history produced the smallest price error. Its advantage over the current price was less than one paisa per forecast. The uncertainty interval across days includes zero. Version 01 remains the reference for saved models.

The [data request](docs/data-request.md) lists the next inputs to seek, including timestamped bid and ask prices, sizes, and data availability times. A fresh test period is needed to confirm any changes.
