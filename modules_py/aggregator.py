def aggregate_results(documents, raw_results, config):
    aggregated = {}

    for doc_type, doc_info in documents.items():
        doc_out = {
            "present": doc_info["present"],
            "pdf": doc_info["pdf_path"].name if doc_info["pdf_path"] else None,
            "informations": {}
        }

        # Si aucun résultat moteur pour ce document
        if doc_type not in raw_results:
            aggregated[doc_type] = doc_out
            continue

        # Parcours des datasets (geom, permanent1, permanent2, etc.)
        for dataset in raw_results.get(doc_type, {}).values():
            for param_name, param in dataset.items():
                # ✅ on recopie TOUTE la structure du paramètre
                doc_out["informations"][param_name] = {
                    "presence": param.get("presence", False),
                    "documents": param.get("documents", {}),
                    "coordonnees": param.get("coordonnees", {}),
                    "unite": param.get("unite"),
                    "key_word": param.get("key_word")
                }

        aggregated[doc_type] = doc_out

    return aggregated
