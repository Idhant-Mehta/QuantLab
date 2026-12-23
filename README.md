# QuantLab · NIFTY call option forecasting

[Latest notebook](version-02/experiments/QuantLab-V2.5.ipynb) · [Model comparison](version-02/README.md#v23-direction-comparison) · [Setup](#setup) · [Data sources](version-02/docs/README.md#dataset-and-reproducibility)

QuantLab uses one-minute market data to forecast **the price of a NIFTY call option** and **whether its premium will rise or fall**. Each Jupyter notebook includes the code, explanations and saved results. You can read them on GitHub without installing Python.

## Start here

| I want to… | Notebook | Guide |
|---|---|---|
| Test price models against the last price | [V2.5 · Price and direction](version-02/experiments/QuantLab-V2.5.ipynb) | [218-session test](version-02/experiments/README.md#v25-price-study) |
| Check directional accuracy | [V2.4 · Accuracy and coverage](version-02/experiments/QuantLab-V2.4.ipynb) | [Results and chart](version-02/experiments/README.md#v24-accuracy-test) |
| Learn pandas and compare classifiers | [V2.3 · Direction models](version-02/QuantLab-V2.3.ipynb) | [Pandas examples](version-02/docs/README.md#learn-the-data-in-v23) |
| Forecast a premium five minutes ahead | [V2.1 · Price and probability](version-02/previous/QuantLab-V2.1.ipynb) | [Price errors](version-02/previous/README.md#v21-results) |
| Run a first experiment offline | [V1 · One, five and fifteen minutes](version-01/QuantLab.ipynb) | [Worked forecast](version-01/README.md#a-five-minute-forecast-in-context) |

**New to the project?** Open V2.3 and start at section 1A to inspect one option contract. Section 3A shows how the model turns candles into training rows. Section 6 shows which moves it missed.

## Latest findings

[V2.5](version-02/experiments/README.md#before-and-after) now trains separate price and direction models. Five-minute accuracy on moving prices increased from **53.20% to 53.31%** on the same 218 historical dates. The gain remains uncertain across expiries. Five-minute daily MAE was ₹3.6473 against ₹3.6541 for the last price. The [revised V1 notebook](version-01/README.md) lets the unchanged price win selection and calibrates intervals separately.

On 103 historical test dates, V2.4 got **53.49%** of five-minute price moves right. The V2.3 reference scored **53.25%** on the same moves. The small gain did not hold across both 2026 tests. The [corrected recall report](version-02/experiments/README.md#corrected-recall-and-later-check) shows why a 94.70% subset caught just 0.159% of all falls and no rises.

V2.5 includes hypothetical cost scenarios. The data lack executable quotes and these tests do not establish profitability.

## Setup

Use Python 3.13. From the repository root, install the [pinned dependencies](notebook-requirements.txt) and launch JupyterLab.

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

Open a notebook, choose the `.venv` Python kernel and select **Restart Kernel and Run All Cells**. Each notebook runs independently. A CPU is sufficient. V1 and V2.1–V2.3 also support optional NVIDIA GPU training for XGBoost.

> [!NOTE]
> V1 uses the [included files](version-01/data/) and writes new outputs to `version-01/results/`. The original [exports](version-01/notebook_models/) remain unchanged. V2.5 downloads up to 409.4 MB and V2.4 up to 517.4 MB on the first run. The [TradeMarkk dataset](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) is for noncommercial educational use under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

## Repository map

| Folder | What lives here |
|---|---|
| [version-01/](version-01/) | Original price models, 13 JSON files, saved estimators and test predictions |
| [version-02/](version-02/) | Reference direction model, comparison table and confusion matrices |
| [experiments/](version-02/experiments/) | V2.5 price, interval and cost study plus V2.4 accuracy and coverage |
| [previous/](version-02/previous/) | Four earlier studies, from the first pilot to V2.2 |
| [docs/](version-02/docs/) | Data sources, pandas guide, research references and [next data request](version-02/docs/data-request.md) |

Downloaded V2 data and model files stay local. See [where each run saves its outputs](version-02/README.md#where-to-find-files).
