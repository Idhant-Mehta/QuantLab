import json
from features_v4 import MODELS, training_data
from train_v4 import train_and_evaluate

if __name__ == "__main__":
    print(json.dumps(train_and_evaluate(training_data(), MODELS)["test"], indent=2))
