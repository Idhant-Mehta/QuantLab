# QuantLab · NIFTY call option forecasting

[Open V2.7](version-02/QuantLab-V2.7.ipynb) · [Compare with V2.6](version-02/README.md#v27-results) · [Setup](#setup) · [Data sources](version-02/docs/README.md#dataset-and-reproducibility)

QuantLab uses one-minute market data to forecast **the price of a NIFTY call option** and **whether its premium will rise or fall**. Each Jupyter notebook includes the code, explanations and saved results. You can read them on GitHub without installing Python.

## Start here

| I want to… | Notebook | Guide |
|---|---|---|
| Run the current direction model | [V2.7 · Five-minute classifier](version-02/QuantLab-V2.7.ipynb) | [Accuracy and tradeoffs](version-02/README.md#v27-results) |
| Test price models against the last price | [V2.5 · Price and direction](version-02/experiments/QuantLab-V2.5.ipynb) | [218-session test](version-02/experiments/README.md#v25-price-study) |
| Check directional accuracy | [V2.4 · Accuracy and coverage](version-02/experiments/QuantLab-V2.4.ipynb) | [Results and chart](version-02/experiments/README.md#v24-accuracy-test) |
| Learn pandas and compare classifiers | [V2.3 · Direction models](version-02/QuantLab-V2.3.ipynb) | [Pandas examples](version-02/docs/README.md#learn-the-data-in-v23) |
| Forecast a premium five minutes ahead | [V2.1 · Price and probability](version-02/previous/QuantLab-V2.1.ipynb) | [Price errors](version-02/previous/README.md#v21-results) |
| Run a first experiment offline | [V1 · One, five and fifteen minutes](version-01/QuantLab.ipynb) | [Worked forecast](version-01/README.md#a-five-minute-forecast-in-context) |

**For the current model**, open V2.7 and choose **Restart Kernel and Run All Cells**. Section 6 compares the predictions and section 9 tests the saved classifier using candles through noon. Section 10 prints precision, recall, F1 and confusion matrices. For a pandas walkthrough, start at section 1A of V2.3.

## Latest findings

V2.7 trains one CatBoost classifier on 34 inputs. It uses the past 55 expiries and updates after each five-expiry block. The model produces two decisions at full coverage. Standard uses a fixed cutoff. Balanced adjusts that cutoff using the frequency of rises in the training data.

On 126 later sessions, V2.6 scored **53.15%** on moves. V2.7 scored **53.26%** with the standard rule and **52.86%** with the balanced rule. Balanced caught 46.60% of rises versus 28.27% for V2.6. Both periods have been examined before. See [results and uncertainty](version-02/README.md#v27-results) before drawing conclusions.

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
> V1 uses the [included files](version-01/data/) and writes new outputs to `version-01/results/`. The original [exports](version-01/notebook_models/) remain unchanged. V2.7 needs up to 914.4 MB of verified public data. The notebooks reuse cached files. Keep the [input manifest](version-02/docs/v26-inputs.json) and [comparison data](version-02/docs/v26-five-minute-reference.csv) with the notebook. The [TradeMarkk dataset](https://huggingface.co/datasets/thetrademarkk/india-index-options-1m) is for noncommercial educational use under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

## Repository map

| Folder | What lives here |
|---|---|
| [version-01/](version-01/) | Original price models, 13 JSON files, saved estimators and test predictions |
| [version-02/](version-02/) | Current five-minute direction model and earlier classifier comparisons |
| [experiments/](version-02/experiments/) | V2.5 price, interval and cost study plus V2.4 accuracy and coverage |
| [previous/](version-02/previous/) | Four earlier studies, from the first pilot to V2.2 |
| [docs/](version-02/docs/) | Data sources, pandas guide, research references and [next data request](version-02/docs/data-request.md) |

Downloaded V2 data and model files stay local. See [where each run saves its outputs](version-02/README.md#where-to-find-files).
