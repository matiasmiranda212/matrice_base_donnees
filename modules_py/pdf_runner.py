def run_pdf_engine(pdf_path, dataset, document_type, config):
    # MODE TEST / MOCK
    test_cfg = config.get("test_mode", {})
    if test_cfg.get("enabled") and test_cfg.get("mock_pdf_engine"):
        return test_cfg["mock_engine_result"]

    engine_name = config.get("pdf_engine", {}).get("engine", "engine_v1")

    if engine_name == "engine_v1":
        from modules_py.pdf_engine.engine_v1 import analyze
    else:
        from modules_py.pdf_engine.engine_v2 import analyze

    # ✅ on transmet maintenant le type de document
    return analyze(pdf_path, dataset, config, document_type)

