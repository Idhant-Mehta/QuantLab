# TradeMarkk data

[Home](../../README.md) · [Input checksums](v26-inputs.json)

## Dataset and reproducibility

The external data notebooks use [TradeMarkk's India Index & Options 1-minute OHLC](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The publisher specifies educational use only and warns that some strikes have incomplete coverage. Obtain properly licensed data before any commercial use.

Keep the existing cache under `version-02/data/trademarkk`. V4 reads `index/NIFTY.parquet` and the 28 weekly `options/NIFTY/YYYY-MM-DD.parquet` files from 25 November 2025 through 2 June 2026 inclusive. The checksum manifest also covers older data. The [source snapshot](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/tree/0f4800e43e6f96cec0794369d78eb4d3c4211ef5) uses the same relative paths. Keep raw files local.

The original [V1 JSON files](../../version-01/data/) are preserved separately. V4 does not use them.
