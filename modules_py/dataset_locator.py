import json

def load_dataset(path):
    if not path.exists():
        raise RuntimeError(f"DATASET_LOAD_ERROR: {path.name} introuvable")

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
