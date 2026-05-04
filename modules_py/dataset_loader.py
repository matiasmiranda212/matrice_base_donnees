import json
from pathlib import Path


def load_dataset(path: Path) -> dict:
    """
    Charge un dataset JSON (template de paramètres).

    Args:
        path (Path): chemin vers le fichier JSON du dataset

    Returns:
        dict: contenu du dataset chargé
    """

    if not path.exists():
        raise RuntimeError(f"DATASET_LOAD_ERROR: fichier introuvable -> {path}")

    if not path.is_file():
        raise RuntimeError(f"DATASET_LOAD_ERROR: ce n'est pas un fichier -> {path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"DATASET_LOAD_ERROR: JSON invalide dans {path} ({e})"
        )
