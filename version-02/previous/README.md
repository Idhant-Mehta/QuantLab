[QuantLab](../../README.md) / [Research index](../../README.md#version-index) / **V2 pilot–2.2 · Archive**

# How much does more history help?

**[Open the offline pilot](QuantLab-V2.ipynb)** · [V2.2 results](#v22-results) · [Next studies](../experiments/README.md) · [Setup](../../README.md#run-the-archived-studies)

Start with the pilot to use the original data offline. The other three notebooks run independently and share a [verified market data cache](../docs/README.md#dataset-and-reproducibility).

| Open notebook | Research question | Details |
|---|---|---|
| [V2.2](QuantLab-V2.2.ipynb) | Does more training history improve direction accuracy? | [Longer history](#v22-results) |
| [V2.1](QuantLab-V2.1.ipynb) | How well can we forecast price and the probability of a rise? | [Price and probability](#v21-results) |
| [V2 external](QuantLab-V2-External.ipynb) | Do matching spot and put prices help? | [Market inputs](#five-minute-results) |
| [V2 pilot](QuantLab-V2.ipynb) | Do nearby strikes help on the original five validation dates? | [V1 validation data](../../version-01/notebook_models/validation_folds.csv) |

## V2.2 data and training

[Open the notebook](QuantLab-V2.2.ipynb)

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

[Open the notebook](QuantLab-V2.1.ipynb)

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

## Five-minute results

[Open the notebook](QuantLab-V2-External.ipynb)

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

The [data request](../docs/data-request.md) lists the next inputs to seek, including timestamped bid and ask prices, sizes, and data availability times. A fresh test period is needed to confirm any changes.

---

[Project home](../../README.md) · [Main notebook](../../version-04/QuantLab-V4.ipynb) · [Data guide](../../version-02/docs/README.md)
