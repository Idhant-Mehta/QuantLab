# QuantLab · Accuracy and coverage

[Home](../../README.md) · [Version 02](../README.md) · [Open V2.4](QuantLab-V2.4.ipynb) · [Setup](../../README.md#setup)

**Can a model call the next five-minute move correctly more than 90% of the time?** This experiment compares the 22-input V2.3 CatBoost model with two alternatives. One adds 14 inputs. The other also learns to recognize unchanged prices. All three must choose rise or fall on every eligible row for the main comparison.

## V2.4 accuracy test

**The 90% target was missed.** The models predicted up or down for every eligible row. The V2.3 and selected V2.4 scores exclude unchanged outcomes. The final column counts them as misses.

| Test period | Sessions | Forecasts | V2.3 | Selected V2.4 | V2.4 including flats |
|---|---:|---:|---:|---:|---:|
| Mar 1 to Aug 1, 2024 | 103 | 176,723 | 53.25% | 53.49% | 53.03% |
| Apr 21 to May 19, 2026 | 20 | 34,900 | 53.57% | 53.56% | 53.09% |
| May 20 to 27, 2026 | 4 | 6,815 | 56.37% | 56.39% | 56.17% |

The 36-input binary model won validation for 2024. It beat V2.3 in 11 of 22 test expiries and lost in the other 11. The model trained on falls, flats and rises won validation for the 2026 replay. Neither showed a consistent improvement. V2.3 remains the reference.

## What happens when we skip uncertain calls?

At a 0.70 cutoff the three-outcome model got 143 of 151 calls right in 2024 (94.70%). All 151 were predictions of declines on expiry day, covering 0.085% of rows. The same rule got 309 of 390 right in the 2026 replay (79.23%) and made zero calls in the final four sessions. Raising the cutoff to 0.80 left just 18 replay calls, with 17 correct. Always predicting a decline on these selected rows matched the model.

![The share of retained rows falls sharply as the minimum model score increases. The 2026 replay reaches 94.44% on just 18 calls.](../docs/figures/v24-coverage.png)

The chart uses the validation winner for each period. A line stops when no predictions qualify. The two winning models calculate their scores differently, so compare thresholds within each period.

## Reproduce the comparison

The 53 additional expiry files span August 3, 2023 through August 1, 2024. Their first trading date is July 28, 2023. The historical model used 23 expiry groups for initial fitting and eight for validation, then refit on all 31. It evaluated the next 22. For the 2026 comparison we kept the original 688,860 training rows and checked the V2.3 probabilities against both saved files.

1. Follow the [shared setup](../../README.md#setup) and open [QuantLab-V2.4.ipynb](QuantLab-V2.4.ipynb). Select **Restart Kernel and Run All Cells**. No earlier run is required.
2. The notebook verifies 144 option files and one spot file from the [shared dataset](../docs/README.md#dataset-and-reproducibility). It trains on CPU and checks the predictions after reloading each selected model.
3. Inspect section 6 for score thresholds and section 7 for the comparison by expiry. If earlier V2.3 predictions are present, section 5 checks the control against them.

| Local file under `version-02/results/v2.4/` | Contents |
|---|---|
| `historical-model.joblib`, `replay-model.joblib` | Fitted validation winners for each training period |
| `historical.csv`, `replay.csv`, `later.csv` | Individual forecasts, actual prices and model scores |
| `thresholds.csv`, `coverage.png` | Accuracy and coverage for each cutoff, plus the chart |

The chart on this page is a snapshot of the saved run. Retraining replaces the local output files.
