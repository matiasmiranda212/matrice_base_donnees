import fitz  # PyMuPDF
import re
import copy
import unicodedata


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def analyze(pdf_path, dataset_template: dict, config: dict, document_type: str):
    dataset = copy.deepcopy(dataset_template)
    doc = fitz.open(pdf_path)

    # Préparer les paramètres
    params = {}
    for name, param in dataset.items():
        kw = param.get("key_word")
        if not kw:
            continue

        tokens = normalize_text(kw).split()
        params[name] = tokens

        param.setdefault("presence", False)
        param.setdefault("documents", {})
        param["documents"].setdefault("note", False)
        param["documents"].setdefault("courrier", False)

        if not isinstance(param.get("coordonnees"), dict):
            param["coordonnees"] = {}
        param["coordonnees"].setdefault("note", [])
        param["coordonnees"].setdefault("courrier", [])

    # Analyse PDF
    for page_number, page in enumerate(doc, start=1):
        words = page.get_text("words")
        if not words:
            continue

        # Grouper les mots par ligne
        lines = {}
        for w in words:
            x0, y0, x1, y1, text, block, line, word_no = w
            lines.setdefault((block, line), []).append(w)

        ordered_lines = [
            sorted(ws, key=lambda w: w[0])
            for _, ws in sorted(lines.items())
        ]

        for i, line_words in enumerate(ordered_lines):
            text_1 = " ".join(w[4] for w in line_words)

            text_2 = ""
            next_words = []
            if i + 1 < len(ordered_lines):
                next_words = ordered_lines[i + 1]
                text_2 = " ".join(w[4] for w in next_words)

            candidates = [
                (text_1, line_words),
                (f"{text_1} {text_2}".strip(), line_words + next_words)
            ]

            for candidate_text, candidate_words in candidates:
                norm_candidate = normalize_text(candidate_text)

                for name, tokens in params.items():
                    if all(tok in norm_candidate for tok in tokens):
                        param = dataset[name]

                        # ✅ Présence
                        param["documents"][document_type] = True
                        param["presence"] = True

                        # ✅ Calcul réel de la bbox
                        x0 = min(w[0] for w in candidate_words)
                        y0 = min(w[1] for w in candidate_words)
                        x1 = max(w[2] for w in candidate_words)
                        y1 = max(w[3] for w in candidate_words)

                        param["coordonnees"][document_type].append({
                            "page": page_number,
                            "text": candidate_text,
                            "x0": x0,
                            "y0": y0,
                            "x1": x1,
                            "y1": y1
                        })

    doc.close()
    return dataset
