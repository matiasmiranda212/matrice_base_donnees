from pathlib import Path


def locate_documents(oe_dir: Path, oe_data: dict, config: dict):
    documents = {}

    for doc_type in config["documents"]["types"]:
        doc_info = oe_data.get(doc_type, {})

        expected = doc_info.get("present", False)
        titre = doc_info.get("titre")

        entry = {
            "present": False,
            "pdf_path": None
        }

        if expected and titre:
            for pdf in oe_dir.glob("*.pdf"):
                if titre.lower() in pdf.name.lower():
                    entry["present"] = True
                    entry["pdf_path"] = pdf
                    break

        documents[doc_type] = entry

    return documents

