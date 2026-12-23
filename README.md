# QuantLab · NIFTY option forecasting

**[V4.0 · Notebook research and training guide](version-04/README.md)** adds call and put forecasts for premium range, realized volatility, implied volatility and market regime. On 18 replay sessions, range MAE fell from ₹15.98 with the prior range to ₹11.44. The calibrated trading policy took no trades. [Inspect the evaluation](version-04/models/v4_report.json).

[Open V4 notebook](version-04/QuantLab-V4.ipynb) · [V5 accuracy/coverage follow-up](version-05/QuantLab-V5.ipynb)

[V6 regime redesign and evidence](version-06/QuantLab-V6.ipynb) — exploratory development results, not an independent test.

[Open V3.2](version-03/QuantLab-V3.2.ipynb) · [Longer horizons](version-03/V3.2.md) · [Open V3.1](version-03/QuantLab-V3.1.ipynb) · [Feature comparison](version-03/V3.1.md) · [Open V3.0](version-03/QuantLab-V3.0.ipynb) · [Compare with V2.7](version-03/README.md#five-minute-comparison) · [Setup](#setup) · [Data sources](version-02/docs/README.md#dataset-and-reproducibility)

QuantLab uses one-minute market data to forecast **the price of a NIFTY call option** and **whether its premium will rise or fall**. Each Jupyter notebook includes the code, explanations and saved results. You can read them on GitHub without installing Python.

## Start here

| I want to… | Notebook | Guide |
|---|---|---|
| Test dedicated 30- and 60-minute models | [V3.2 · Longer horizons](version-03/QuantLab-V3.2.ipynb) | [Matched trades and costs](version-03/V3.2.md) |
| Compare feature subsets | [V3.1 · Direct classifier](version-03/QuantLab-V3.1.ipynb) | [Feature selection and results](version-03/V3.1.md) |
| Run the two-stage experiment | [V3.0 · Five, fifteen and thirty minutes](version-03/QuantLab-V3.0.ipynb) | [Accuracy and trading simulations](version-03/README.md) |
| Run the five-minute benchmark | [V2.7 · Five-minute classifier](version-02/QuantLab-V2.7.ipynb) | [Accuracy and tradeoffs](version-02/README.md#v27-results) |
| Test price models against the last price | [V2.5 · Price and direction](version-02/experiments/QuantLab-V2.5.ipynb) | [218-session test](version-02/experiments/README.md#v25-price-study) |
| Check directional accuracy | [V2.4 · Accuracy and coverage](version-02/experiments/QuantLab-V2.4.ipynb) | [Results and chart](version-02/experiments/README.md#v24-accuracy-test) |
| Learn pandas and compare classifiers | [V2.3 · Direction models](version-02/QuantLab-V2.3.ipynb) | [Pandas examples](version-02/docs/README.md#learn-the-data-in-v23) |
| Forecast a premium five minutes ahead | [V2.1 · Price and probability](version-02/previous/QuantLab-V2.1.ipynb) | [Price errors](version-02/previous/README.md#v21-results) |
| Run a first experiment offline | [V1 · One, five and fifteen minutes](version-01/QuantLab.ipynb) | [Worked forecast](version-01/README.md#a-five-minute-forecast-in-context) |

**Start with V3.2** for the longer directional forecasts in Jupyter. For the earlier feature selection study, open V3.0 and choose **Restart Kernel and Run All Cells**. Then run V3.1 for feature selection. In V3.0, section 7 compares the strategies and section 9 reports three-class metrics. The notebook reuses the V2 cache and requires about 918 MB of verified public data.

## Earlier notebook findings

**V3.2 improved endpoint accuracy on the later replay but lost more per trade with ATR exits.** The 30-minute model called a rise only 10.4% of the time. The 60-minute model called one 16.4% of the time. Always predicting a decline was more accurate than either model. In 5,000 expiry-group resamples, the 95% ranges for the accuracy change against V3.1 crossed zero at both horizons. Keep V3.2 experimental.

The dedicated models scored **55.87%** at 30 minutes and **54.30%** at 60 minutes on the later 126 sessions. With volatility-based exits, the estimated net changes per unit were −₹0.5672 and −₹0.7992. The average holding times were 11.2 and 12.1 minutes. [Compare both models with V3.1 and always predicting a fall](version-03/V3.2.md).

### V3.1 comparison

V3.1 retained **25 of 48 inputs**. On the 126 later sessions, full-coverage five-minute accuracy was **52.78%**. Relative to the otherwise identical 48-input control, the change was +0.04 percentage points and +0.098 rupees per traded unit after estimated costs. [See all three versions](version-03/V3.1.md).

### V3.0 comparison

**Keep V2.7 as the five-minute benchmark.** V3 made 1,609 fewer correct calls on the later 217,744 moves. The difference was −0.74 percentage points, with a descriptive 95% range of −1.23 to −0.27 points when resampling whole expiries. Neither version showed positive net results under the shared cost assumptions in either weekly replay.

On the 126 later sessions, V2.7 Standard scored **53.26%** and V3 Forced scored **52.52%** on identical five-minute moves. Their estimated net changes per traded unit were −₹1.251 and −₹1.218. V3 Policy called 0.35% of eligible minutes and made 139 simulated trades. It lost an estimated ₹2.23 per traded unit.

The tests use estimated costs and recorded closes. [See horizons, comparisons and limitations](version-03/README.md).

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
| [version-02/](version-02/) | Five-minute benchmark and earlier classifier comparisons |
| [version-03/](version-03/) | Two-stage classifier and trading simulations |
| [experiments/](version-02/experiments/) | V2.5 price, interval and cost study plus V2.4 accuracy and coverage |
| [previous/](version-02/previous/) | Four earlier studies, from the first pilot to V2.2 |
| [docs/](version-02/docs/) | Data sources, pandas guide, research references and [next data request](version-02/docs/data-request.md) |

Downloaded data and fitted V2 and V3 model files stay local. See [where each run saves its outputs](version-02/README.md#where-to-find-files).
