import json

def load_donnees_etude(path, config):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise RuntimeError("DONNEES_ETUDE_INVALID: racine non dictionnaire")

    return data
