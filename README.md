# QuantLab | NIFTY call premium forecasting

QuantLab uses one-minute market data to predict the future price of a NIFTY call option in rupees per unit. It compares each price model with a simple forecast that the premium will stay at its current value.

**Start with [V2.3 · Learn pandas and compare direction models](version-02/QuantLab-V2.3.ipynb)**. Section 1A explores a real one-minute options file. Section 3A explains the training table, section 4 compares forecasting methods and section 6 shows which moves the model missed. [V2.2](version-02/previous/QuantLab-V2.2.ipynb) tests additional training history. Use [V2.1](version-02/previous/QuantLab-V2.1.ipynb) for five-minute price estimates and [Version 01](version-01/QuantLab.ipynb) for forecasts at three horizons.

**[V2.4 · Can direction accuracy exceed 90%?](version-02/experiments/QuantLab-V2.4.ipynb)** tests two new CatBoost variants on 103 additional historical test dates and compares prediction accuracy with how often each model makes a call.

## Folder guide

```text
quantwork/
├── README.md
├── notebook-requirements.txt
├── version-01/
│   ├── QuantLab.ipynb             Original price models
│   ├── data/                      Supplied JSON files
│   ├── notebook_models/           Trained models and evaluation files
│   ├── docs/                      Forecast example
│   └── README.md
└── version-02/
    ├── QuantLab-V2.3.ipynb        Current direction notebook
    ├── experiments/               V2.4 accuracy and coverage study
    ├── previous/                  Four earlier notebooks
    ├── data/trademarkk/           Downloaded market data
    ├── results/                   Saved models and metrics by version
    ├── docs/                      Market data request
    └── README.md
```

The reference classifier is in `version-02/results/v2.3/direction.joblib`. The [Version 02 guide](version-02/README.md#where-to-find-files) explains the other outputs. The Version 02 data and results stay local. Running a notebook creates its required folders on a new checkout.

## Notebook history

| Version | Open this notebook | What it does |
|---|---|---|
| [01](version-01/README.md) | [QuantLab.ipynb](version-01/QuantLab.ipynb) | Compares Ridge, Huber, Random Forest and XGBoost at 1, 5 and 15 minutes. Saves fitted models and test predictions. |
| [02](version-02/README.md) | [QuantLab-V2.ipynb](version-02/previous/QuantLab-V2.ipynb) | Tests whether prices at nearby strikes help and trains a separate up/down classifier. |
| [02](version-02/README.md) | [QuantLab-V2-External.ipynb](version-02/previous/QuantLab-V2-External.ipynb) | Compares short and long call histories, then adds NIFTY spot and put prices on the same test rows. |
| [02.1](version-02/README.md) | [QuantLab-V2.1.ipynb](version-02/previous/QuantLab-V2.1.ipynb) | Compares Huber and XGBoost, scores rise probabilities on all outcomes, and saves the selected research models. |
| [02.2](version-02/README.md) | [QuantLab-V2.2.ipynb](version-02/previous/QuantLab-V2.2.ipynb) | Adds 31 expiry files, compares identical models with different training histories, and checks rise and fall recall. |
| [02.3](version-02/README.md) | [QuantLab-V2.3.ipynb](version-02/QuantLab-V2.3.ipynb) | Compares logistic regression, PCA, K-means features, AdaBoost, CatBoost, LightGBM, XGBoost and three blends. Includes an optional t-SNE visualization. |
| [02.4](version-02/README.md) | [QuantLab-V2.4.ipynb](version-02/experiments/QuantLab-V2.4.ipynb) | Checks the 90% target with additional inputs, a model that learns flat outcomes and a separate test of high scores. |

## Datasets

| Source | Coverage used | Location |
|---|---|---|
| [Original NIFTY call files](version-01/data/) | 13 JSON files, 23,600 one-minute candles on 14 dates in November 2025 and October 2026 | Included in `version-01/data/`. The Version 02 pilot reuses these files. |
| [TradeMarkk · India Index & Options 1-minute OHLC on Hugging Face](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) | V2.4 adds 53 earlier expiries to the V2.3 sample, covering 250 additional dates from July 2023 to August 2024. | V2.4 verifies 513.4 MB in `version-02/data/trademarkk/`. It downloads only missing files. Git ignores this cache. |

The public dataset is for **noncommercial educational use** under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The [Version 02 guide](version-02/README.md#dataset-and-reproducibility) links to the exact snapshot and explains the checks. The original files and the public feed are kept separate.

## Setup

Open the repository folder in VS Code or JupyterLab. You can read the saved charts and results without retraining. To run the notebooks, install the [shared dependencies](notebook-requirements.txt) once from the repository root using Python 3.13.

### Windows PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r notebook-requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

### macOS or Linux

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r notebook-requirements.txt
.venv/bin/python -m jupyterlab
```

1. Open one of the notebooks above and select the `.venv` kernel. Each notebook works from its own folder or the repository root.
2. Choose **Restart Kernel and Run All Cells**. A CPU is sufficient. Versions 01, 02.1, 02.2 and 02.3 can also train XGBoost on a compatible NVIDIA GPU.
3. Each Version 02 notebook runs independently. The pilot reads the included Version 01 validation results. None overwrites the Version 01 models.

> **Before rerunning Version 01**, back up any [saved models and reports](version-01/notebook_models/) you want to keep. Running all cells replaces those files.

## What the tests showed

[V2.4](version-02/README.md#v24-accuracy-test) reached **53.49%** on moving prices across 103 additional historical test dates, compared with 53.25% for V2.3. The difference did not consistently repeat in 2026. Scores over 90% appeared only on small subsets.

In [V2.3](version-02/README.md#v23-direction-comparison), **CatBoost** scored 53.09% across 11 validation windows versus 52.57% for the majority baseline. Logistic regression caught more rises and led on balanced accuracy. CatBoost remains a research candidate. The study found no decisive advantage over the other leading methods.

In [V2.2](version-02/README.md#v22-results), the new blend predicted 56.34% of five-minute moves correctly on four additional May sessions, compared with 54.50% for V2.1. The longer replays favored V2.1. The extra history has yet to show a consistent advantage.

In [V2.1](version-02/README.md#v21-results), XGBoost improved the probability estimates for a price rise. At the default 50% cutoff it detected only 17.49% of rises on the separate historical test. The original Huber model still won validation for price. Its historical test error was ₹4.1703 versus ₹4.1807 for the current price.

In [Version 01](version-01/README.md#test-results), Ridge narrowly beat the current price at one minute. The current price was more accurate at five and fifteen minutes.

In [Version 02](version-02/README.md#five-minute-results), the model trained on 98 days of call history had a mean absolute error of ₹6.8035 across 34,900 five-minute forecasts. The current price scored ₹6.8113. The difference was less than one paisa per forecast, and the model won on 11 of 20 test days. Adding spot and puts did not improve the result.

The experiments cover different dates and contracts. Compare models within each test. These results do not establish a reliable trading advantage. Neither version simulates order execution or trading costs.

[Original V1.0 snapshot](https://github.com/Idhant-Mehta/QuantLab/tree/v1.0.0) · [Version 01 forecast example](version-01/docs/forecast-example.png) · [Data request for future research](version-02/docs/data-request.md)
