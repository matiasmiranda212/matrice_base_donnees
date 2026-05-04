#!/usr/bin/env python3
import sys
from pathlib import Path

# ------------------------------------------------------------
# PYTHONPATH : dossier de l’orchestrateur
# ------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

import json
from datetime import datetime
import yaml

from modules_py.structure_check import check_structure
from modules_py.etude_loader import load_donnees_etude
from modules_py.pdf_locator import locate_documents
from modules_py.dataset_loader import load_dataset
from modules_py.pdf_runner import run_pdf_engine
from modules_py.aggregator import aggregate_results


# ------------------------------------------------------------
def load_config():
    config_path = BASE_DIR / "pipeline.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ------------------------------------------------------------
def main():
    config = load_config()
    workdir = Path.cwd()

    # --------------------------------------------------------
    # CONTEXTE PIPELINE
    # --------------------------------------------------------
    context = {
        "pipeline": config["pipeline"]["name"],
        "version": config["pipeline"]["version"],
        "timestamp": datetime.utcnow().isoformat()
    }

    # --------------------------------------------------------
    # 1️⃣ Validation de la structure
    # --------------------------------------------------------
    check_structure(workdir, config)

    # --------------------------------------------------------
    # 2️⃣ Chargement donnees_etude.json
    # --------------------------------------------------------
    donnees_etude = load_donnees_etude(
        workdir / config["paths"]["donnees_etude"],
        config
    )

    # --------------------------------------------------------
    # 3️⃣ Traitement OE par OE
    # --------------------------------------------------------
    for oe_id, oe_data in donnees_etude.items():
        print(f"▶ Traitement {oe_id}")
        oe_dir = workdir / oe_id

        # 3.1 Repérage des documents
        documents = locate_documents(
            oe_dir=oe_dir,
            oe_data=oe_data,
            config=config
        )

        raw_results = {}

        for doc_type, doc_info in documents.items():
            raw_results[doc_type] = {}

            if not doc_info["present"]:
                continue

            pdf_path = doc_info["pdf_path"]

            # 3.2 Application de chaque dataset
            for dataset_name, dataset_cfg in config["datasets"].items():
                dataset_template = load_dataset(
                    Path(config["paths"]["modules_json"]) / dataset_cfg["file"]
                )

                dataset_result = run_pdf_engine(
                    pdf_path=pdf_path,
                    dataset=dataset_template,
                    document_type=doc_type,
                    config=config
                )

                raw_results[doc_type][dataset_name] = dataset_result

        # ----------------------------------------------------
        # 4️⃣ Agrégation (structure database conservée)
        # ----------------------------------------------------
        aggregated_documents = aggregate_results(
            documents=documents,
            raw_results=raw_results,
            config=config
        )

        # ----------------------------------------------------
        # 5️⃣ Écriture JSON DANS LE DOSSIER DE L’OE
        # ----------------------------------------------------
        oe_output = {
            "meta": context,
            "oe": oe_id,
            "documents": aggregated_documents
        }

        oe_output_path = oe_dir / "output_extraction.json"
        with open(oe_output_path, "w", encoding="utf-8") as f:
            json.dump(
                oe_output,
                f,
                indent=config["output"]["indent"],
                ensure_ascii=config["output"]["ensure_ascii"]
            )

        print(f"✅ Output écrit : {oe_output_path}")

    print("\n✅ Pipeline terminée avec succès")


# ------------------------------------------------------------
if __name__ == "__main__":
    main()
