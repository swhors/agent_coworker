import json


def load_configs() -> dict:
    with open("config.json", "r") as f:
        return json.load(f)
