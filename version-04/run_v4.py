import json
from features_v4 import MODELS, training_data
from train_v4 import train_and_evaluate

if __name__ == "__main__":
    try:
        data = training_data()
    except FileNotFoundError as exc:
        raise SystemExit(
            f"{exc}\nPrepare the market data first. Open version-04/QuantLab-V4.ipynb "
            "and run the data setup with DOWNLOAD_MISSING = True."
        ) from exc
    print(json.dumps(train_and_evaluate(data, MODELS)["test"], indent=2))
