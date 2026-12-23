[QuantLab](../../README.md) / [Research index](../../README.md#version-index) / **Data guide**

# Market data and reproducibility

**[Prepare V4](#v4)** · [Earlier versions](#earlier-versions) · [Checksums](v26-inputs.json) · [Pandas examples](#learn-the-data-in-v23) · [Model review](#model-review-inputs) · [Data request](data-request.md)

| Study | Required inputs | First step |
| --- | --- | --- |
| Hybrid | Index, 26 earlier expiries, 28 V4 expiries and the July 7 stress contract | Set `DOWNLOAD_MISSING = True` in the [hybrid notebook](../../hybrid/QuantLab.ipynb). It checks both [base](v26-inputs.json) and [extra](review-extra.json) manifests. |
| V4 | Spot index and 28 expiries, about 100 MB | Set `DOWNLOAD_MISSING = True` in the [V4 notebook](../../version-04/QuantLab-V4.ipynb) |
| V1 and V2 pilot | 13 local JSON files | [Inspect the bundled files](../../version-01/data/) |
| V2.7 | 256 files, about 914 MB | Run the [V2.7 setup cells](../QuantLab-V2.7.ipynb) |
| Model review | V2.7 plus five expiries | [Get the extra files](#model-review-inputs) |

## Dataset and reproducibility

The external data notebooks use [TradeMarkk's India Index & Options 1-minute OHLC](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The publisher specifies educational use only and warns that some strikes have incomplete coverage. Obtain properly licensed data before any commercial use.

### V4

Keep the existing cache under `version-02/data/trademarkk`. V4 reads `index/NIFTY.parquet` and the 28 weekly `options/NIFTY/YYYY-MM-DD.parquet` files from 25 November 2025 through 2 June 2026 inclusive. The checksum manifest also covers older data. The [source snapshot](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5) uses the same relative paths. Keep raw files local.

The original [V1 JSON files](../../version-01/data/) are preserved separately. V4 does not use them.

### Earlier versions

| Notebook | Inputs | Approximate download on a fresh checkout |
|---|---|---:|
| [V1](../../version-01/QuantLab.ipynb) and [V2 pilot](../previous/QuantLab-V2.ipynb) | [13 bundled JSON files](../../version-01/data/) | None |
| [V2 external](../previous/QuantLab-V2-External.ipynb) | 28 option files and spot | 100 MB |
| [V2.1](../previous/QuantLab-V2.1.ipynb) | 58 option files and spot | 207 MB |
| [V2.2](../previous/QuantLab-V2.2.ipynb) and [V2.3](../QuantLab-V2.3.ipynb) | 91 option files including the two later expiries, plus spot | 340 MB |
| [V2.4](../experiments/QuantLab-V2.4.ipynb) | 145 option files and spot | 517 MB |
| [V2.6](../QuantLab-V2.6.ipynb) and [V2.7](../QuantLab-V2.7.ipynb) | 255 expiry files and spot across three spans between June 2021 and May 2026 | 914 MB |
| [V2.5](../experiments/QuantLab-V2.5.ipynb) | 111 earlier option files and spot, June 2021 to July 2023 | 409 MB |

V2.7 uses the same 256 pinned files as V2.6 and checks the [V2.6 daily reference](v26-five-minute-reference.csv) before comparing results. To regenerate that reference after running V2.6, keep the first eight columns of `results/v2.6/daily.csv` in their original order. No fitted V2.6 model is required to run V2.7. The archived periods have been used in earlier studies.

V2.6 uses a [pinned SHA-256 manifest](v26-inputs.json) and a [frozen V2.5 reference](v25-five-minute-reference.csv). The reference contains 344 daily records. Each includes counts and a digest of sorted contract keys, prices and targets, without the raw bars. The first 218 dates come from the V2.5 five-minute direction export. The other 126 use the same saved V2.5 classifier on later data with its original 38 feature definitions. Every V2.6 run checks the digests before comparing results.

The archive has gaps, including October–November 2025. The notebook processes the three spans separately. It covers 1,201 sessions in all. The two July 2026 dates reviewed in V2.4 are outside the V2.6 replay.

V2.5 uses spot, calls, puts, volume and the preceding observed session’s closing open interest ratio when available. The study flags missing open interest. It has no synchronized futures, IV, Greeks or bid/ask quotes. See the [data request](data-request.md).

The original 23,600 candles span 14 dates in November 2025 and October 2026. These files stay separate from the public feed. The notebooks share verified downloads and fetch only missing files. Each notebook records the exact inputs for its experiment.

### Original external experiment

V2.1 added 32 earlier expiries to the original 26 modelling expiries. The details below describe the [first external comparison](../previous/QuantLab-V2-External.ipynb).

- **Source files** come from a [fixed snapshot](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5). The notebook reads one [NIFTY spot file](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/blob/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/index/NIFTY.parquet) and 28 [option expiry files](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY).
- **Local storage** is `version-02/data/trademarkk/`. The first run downloads about 100 MB and verifies SHA-256 checksums. Later runs reuse verified files offline. The cache stays out of Git.
- **Feed comparison** uses two November 2025 expiry files. All 10,125 overlapping timestamps matched the original feed, but only 62.2% of closes were identical. The experiment keeps the two price histories separate.
- **Training and testing** use the remaining 26 expiries. Each day starts with five fixed strikes around the first completed spot bar. The notebook matches calls and puts by minute, strike and expiry. It leaves missing data unfilled and tests a one-minute delay in external inputs.

## Learn the data in V2.3

Open [V2.3](../QuantLab-V2.3.ipynb) at section 1A. Run the setup cells first, then use **Shift+Enter** to run each example. In `import pandas as pd`, `pd` is the library nickname. In `df.head()`, `df` is the table you want to inspect. The [pandas introduction](https://pandas.pydata.org/docs/user_guide/10min.html) is a useful companion.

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

## Research references

- [McElfresh et al., NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/f06d5ebd4ff40b40dd97e30cee632123-Abstract.html) compared 19 algorithms on 176 tabular datasets. Performance often depended on the dataset and tuning. This supports comparing linear models and boosted trees locally before investing in neural networks.
- [Bali et al., Review of Financial Studies 2023](https://academic.oup.com/rfs/article/36/9/3548/7056660) found predictive value in nonlinear combinations of equity-option and underlying-stock characteristics. Their target differs from a five-minute move in a NIFTY call. The paper motivates the paired market features and cannot establish a winning model here.
- [Research on order imbalance at the NSE](https://www.sciencedirect.com/science/article/pii/S1544612320316779) found a short-lived relationship with returns in active stocks. A useful next experiment would add time-stamped bid and ask sizes for options, then measure the effect on the same dates. The existing candle data cannot reproduce that order-book analysis.

## Model review inputs

The [standalone regime study](../../QuantLab-Model-Review.ipynb) used the full V2.7 cache plus five expiry files. To reproduce the saved run, prepare the 256 files using the data setup in [V2.7](../QuantLab-V2.7.ipynb). Save these additional files under `version-02/data/trademarkk/options/NIFTY/` using the linked filenames.

[2025-10-28.parquet](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/resolve/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY/2025-10-28.parquet) · [2025-11-11.parquet](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/resolve/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY/2025-11-11.parquet) · [2025-11-18.parquet](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/resolve/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY/2025-11-18.parquet) · [2026-06-09.parquet](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/resolve/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY/2026-06-09.parquet) · [2026-07-07.parquet](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/resolve/0f4800e43e6f96cec0794369d78eb4d3c4211ef5/options/NIFTY/2026-07-07.parquet)

Run the study from the project root. It verifies all 261 files against the [V2.7 checksums](v26-inputs.json) and the [five extra checksums](review-extra.json). Some files only contribute to the cache inventory. The analysis filters its weekly pairs through 2 June 2026 and skips gaps longer than eight days.

---

[Project home](../../README.md) · [Main notebook](../../hybrid/QuantLab.ipynb) · [Data guide](../../version-02/docs/README.md)
