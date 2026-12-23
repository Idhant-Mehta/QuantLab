[QuantLab](../README.md) / [Research index](../README.md#version-index) / **V3 · Archive**

# Two-stage forecasts and feature selection

**[V3.0 · Two stages](QuantLab-V3.0.ipynb)** · [V3.1 · Feature selection](V3.1.md) · [V3.2 · Longer horizons](V3.2.md) · [Setup](#training-and-reproduction)

**V2.7 remained the stronger five-minute benchmark.** V3.0 made 1,609 fewer correct calls on 217,744 matched moves. The difference was −0.74 percentage points. Resampling whole expiries gave a descriptive 95% range from −1.23 to −0.27 points. Both models lost money after simulated costs in both weekly replays.

On the 126 later sessions, V2.7 Standard scored **53.26%** and V3 Forced scored **52.52%** on identical five-minute moves. Their estimated net changes per traded unit were −₹1.251 and −₹1.218. V3 Policy called 0.35% of eligible minutes and made 139 simulated trades. It lost an estimated ₹2.23 per traded unit.

## Five-minute comparison

| Replay | Minutes | Rule | Coverage | Moving accuracy | Trades | Net / unit (₹) | Total (₹) | Profit factor | Drawdown (₹) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Historical | 5 | V2.7 Standard | 100.00% | 53.45% | 63,184 | -1.039 | -65,663.2 | 0.57 | 65,710.5 |
| Historical | 5 | V3 Forced | 100.00% | 52.67% | 63,184 | -1.030 | -65,090.4 | 0.57 | 65,113.8 |
| Historical | 5 | V3 Policy | 0.81% | 57.61% | 542 | -0.600 | -325.1 | 0.77 | 391.4 |
| Later | 5 | V2.7 Standard | 100.00% | 53.26% | 36,515 | -1.251 | -45,673.7 | 0.68 | 45,735.9 |
| Later | 5 | V3 Forced | 100.00% | 52.52% | 36,515 | -1.218 | -44,472.3 | 0.68 | 44,514.9 |
| Later | 5 | V3 Policy | 0.35% | 46.96% | 139 | -2.233 | -310.4 | 0.51 | 394.5 |
| June | 5 | V2.7 Standard | 100.00% | 53.47% | 1,288 | -1.592 | -2,050.9 | 0.52 | 2,157.5 |
| June | 5 | V3 Forced | 100.00% | 52.45% | 1,288 | -1.623 | -2,090.4 | 0.52 | 2,125.4 |
| June | 5 | V3 Policy | 0.23% | 83.33% | 5 | +2.591 | +13.0 | 16.87 | 0.8 |

**How to read the tables.** Accuracy scores moves only. Coverage includes flat and unavailable outcomes. Trades use a slower nonoverlapping grid per strike with one-minute delayed entry. A fall assumes a short call. Total adds realized changes at one unit per trade, with up to five simultaneous strikes. Drawdown measures the largest decline from a realized peak after summing concurrent exits. No actual fills, portfolio capital, lot sizing, margin or assignment are modeled. These simulations cannot establish live profitability.

![Five-minute accuracy, coverage and estimated changes on the later replay](comparison.png)

### Decision rules

- **V2.7 Standard** uses the original 34 inputs and a fixed 0.50 cutoff. **V2.7 Selective** requires confidence of at least 0.551289. Both are recomputed.
- **V3 Forced** takes a direction for every eligible minute, even though its direction classifier learned from larger moves. Compare this with Standard.
- **V3 Gate** predicts rise, fall or neutral. The first classifier must assign at least 50% to a large move before the second supplies direction.
- **V3 Policy** can also skip a direction when its joint probability falls below a validation cutoff. If no candidate has positive simulated net change with sufficient observations, 1.01 disables that side.
- **V2.7 on V3 calls** uses Standard only when Policy predicts. The matched subset was defined by V3.

## Selective and longer-horizon results

| Replay | Minutes | Rule | Coverage | Moving accuracy | Trades | Net / unit (₹) | Total (₹) | Profit factor | Drawdown (₹) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Historical | 5 | V2.7 Selective | 22.43% | 58.48% | 14,069 | -0.881 | -12,393.2 | 0.52 | 12,401.7 |
| Historical | 5 | V3 Gate | 85.45% | 51.94% | 54,320 | -1.030 | -55,964.0 | 0.60 | 56,038.9 |
| Historical | 5 | V2.7 on V3 calls | 0.81% | 57.94% | 542 | -0.511 | -277.1 | 0.80 | 342.5 |
| Historical | 15 | V3 Forced | 100.00% | 52.48% | 23,967 | -0.977 | -23,405.0 | 0.74 | 23,713.3 |
| Historical | 15 | V3 Gate | 90.30% | 51.19% | 21,454 | -0.997 | -21,389.7 | 0.74 | 21,780.4 |
| Historical | 15 | V3 Policy | 4.08% | 56.94% | 971 | -0.998 | -969.1 | 0.72 | 1,400.2 |
| Historical | 30 | V3 Forced | 100.00% | 53.11% | 11,988 | -0.976 | -11,704.7 | 0.82 | 12,250.2 |
| Historical | 30 | V3 Gate | 92.44% | 51.94% | 10,995 | -1.040 | -11,439.1 | 0.81 | 11,977.7 |
| Historical | 30 | V3 Policy | 7.39% | 58.43% | 875 | -2.470 | -2,161.5 | 0.54 | 2,217.5 |
| Later | 5 | V2.7 Selective | 17.26% | 58.81% | 6,077 | -1.074 | -6,525.2 | 0.64 | 6,525.2 |
| Later | 5 | V3 Gate | 83.35% | 51.88% | 30,732 | -1.230 | -37,797.3 | 0.70 | 37,919.2 |
| Later | 5 | V2.7 on V3 calls | 0.35% | 47.35% | 139 | -2.233 | -310.4 | 0.51 | 394.5 |
| Later | 15 | V3 Forced | 100.00% | 53.91% | 13,850 | -1.272 | -17,616.3 | 0.80 | 17,821.5 |
| Later | 15 | V3 Gate | 86.17% | 53.06% | 11,787 | -1.163 | -13,709.3 | 0.82 | 14,014.4 |
| Later | 15 | V3 Policy | 2.94% | 59.21% | 403 | -0.630 | -254.0 | 0.90 | 846.2 |
| Later | 30 | V3 Forced | 100.00% | 56.12% | 6,930 | -0.606 | -4,197.0 | 0.93 | 5,578.5 |
| Later | 30 | V3 Gate | 92.69% | 55.39% | 6,393 | -0.488 | -3,120.1 | 0.94 | 5,262.1 |
| Later | 30 | V3 Policy | 22.16% | 57.48% | 1,529 | -0.493 | -753.1 | 0.94 | 2,321.1 |
| June | 5 | V2.7 Selective | 7.43% | 60.73% | 83 | +0.075 | +6.3 | 1.03 | 69.7 |
| June | 5 | V3 Gate | 87.85% | 52.84% | 1,163 | -1.748 | -2,033.1 | 0.50 | 2,136.4 |
| June | 5 | V2.7 on V3 calls | 0.23% | 33.33% | 5 | -2.066 | -10.3 | 0.31 | 15.0 |
| June | 15 | V3 Forced | 100.00% | 54.34% | 491 | -1.330 | -653.0 | 0.74 | 724.0 |
| June | 15 | V3 Gate | 91.76% | 55.53% | 440 | -1.048 | -461.0 | 0.79 | 717.0 |
| June | 15 | V3 Policy | 0.37% | 62.96% | 4 | +2.687 | +10.7 | 24.99 | 0.4 |
| June | 30 | V3 Forced | 100.00% | 56.62% | 253 | -0.377 | -95.3 | 0.94 | 662.8 |
| June | 30 | V3 Gate | 99.03% | 56.68% | 248 | -0.399 | -98.9 | 0.93 | 662.8 |
| June | 30 | V3 Policy | 0.19% | 100.00% | 0 | — | +0.0 | — | 0.0 |

Only the five-minute target matches V2.7. Each horizon has its own terminal label, cutoff and grid. High conditional accuracy can reflect the tendency of selected contracts to fall. See the fall-only baseline in section 7 and the three-class metrics in section 9.

[Download the full comparison](comparison.csv) for all horizons, matched controls, cost sensitivity and per-class metrics. Rise and fall recall in this CSV are conditional on taking a direction on a moving outcome. The three-class report in the notebook includes neutral predictions.

### What the results mean

- **Three classes.** On the later five-minute replay, Gate classified 35.71% of outcomes correctly. Picking the largest of the three joint probabilities scored 46.15%. Always predicting neutral scored 46.06%. This target differs from direction on moving prices.
- **Fifteen minutes.** The later selective rule scored 59.21% on 2.94% coverage versus 58.66% for always calling a fall on the same moving outcomes. Its 403 simulated trades lost ₹0.63 per unit on average.
- **Thirty minutes.** The later forced rule scored 56.12%, below the 56.28% fall-only baseline. The selective rule only called falls on moving outcomes.
- **June stress test.** The 83.33% selective five-minute result is 15 correct out of 18 moves, all predictions of a fall, with only five simulated trades. Identical accuracy from always calling a fall on those moves and a single expiry give little evidence of a repeatable advantage.

## Evaluation windows

- **Historical** covers 218 sessions from 9 September 2022 to 27 July 2023.
- **Later** covers 126 sessions from 19 November 2025 to 27 May 2026. These two windows have been studied in earlier versions. The notebook resamples whole expiry groups to keep overlapping labels and strikes together.
- **June** uses 10 eligible sessions from the reserved 16–30 June 2026 span of the July 7 contract. Both methods freeze the final weekly replay fits. With one expiry and a longer time to expiry, this is a stress test. No later weekly holdout with comparable spot coverage was available in the pinned data.

## Training and reproduction

1. Install the [shared requirements](../notebook-requirements.txt) using Python 3.13. Run all cells from the repository root or this folder. CPU training takes several minutes.
2. Keep the [manifest](../version-02/docs/v26-inputs.json) in place. The notebook adds the July 7 checksum and verifies 256 expiry files and one spot file (918 MB) under `version-02/data/trademarkk/`. [TradeMarkk data](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5) is for noncommercial educational use. No previous fitted models are needed.
3. Train six CatBoost classifiers per update, two each for 5, 15 and 30 minutes. Use 45 expiry groups for fitting on every fifth clock minute from 09:37, ten for calibration and ten for selecting separate rise and fall cutoffs. Update every five expiry groups. V2.7 retains its 55-group fit. This tests complete procedures including different training periods and sampling.
4. The 48 public inputs include option-derived IV, forward delta and gamma proxies, spot returns, realized variation, expiry status and call volume. Calculations assume zero discounting and use calendar time. Real quotes, Greeks and futures were unavailable.
5. Local `results/` contains `two_stage.joblib`, audits, cutoff histories, forecasts and metric tables. Load only trusted files. For a new partial day, pass the same grid to `examples(grid, historical=False)`, then call `infer(restored[h], rows[rows.minute <= 930 - h])`. Saved fits are historical and require retraining for new markets.

### Optional private data

Leave `USE_PRIVATE=False` to reproduce the public study. To supply authorized data, place `context.parquet` in the ignored `version-03/private/` folder and enable the flag. Each unique row needs ISO date string `expiry`, integer `strike`, time-zone-aware `available_at`, and numeric `bid`, `ask`, `bid_size`, `ask_size`, `future`, `oi`. Use call quotes and synchronous futures and OI snapshots with publication timestamps. The backward join expires after 60 seconds. Quotes enter as features only. Keep private notebook outputs out of public commits.

### Simulation assumptions

For comparable scenarios, all dates use 0.15% sell-side STT on premium, 0.003% buy-side stamp duty, ₹10 per crore SEBI fees each side and 18% GST on modeled service charges. [NSE levies](https://www.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies) Exchange and IPFT charges total ₹3,553 per crore of premium each side. [NSE circular FA73061](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf)

Assume ₹0.60 round-trip brokerage before GST and ₹0.20 slippage per unit. The `flat_010` column reproduces the older ₹0.10 cost scenario separately. Missing entry or exit pairs are counted and excluded from measured returns. Ratios without losses or trades are undefined. No trades give zero total.

---

[Project home](../README.md) · [Main notebook](../version-04/QuantLab-V4.ipynb) · [Data guide](../version-02/docs/README.md)
