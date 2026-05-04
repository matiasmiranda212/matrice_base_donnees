from pathlib import Path

def check_structure(workdir: Path, config: dict):
#    template_dir = workdir / config["paths"]["template_dir"]
    donnees_etude = workdir / config["paths"]["donnees_etude"]

#   if not template_dir.exists():
#        raise RuntimeError("STRUCTURE_INVALID: dossier template manquant")

    if not donnees_etude.exists():
        raise RuntimeError("STRUCTURE_INVALID: donnees_etude.json manquant")

    oe_prefix = config["structure"]["oe_prefix"]
    oe_dirs = [d for d in workdir.iterdir() if d.is_dir() and d.name.startswith(oe_prefix)]

    if not oe_dirs:
        raise RuntimeError("STRUCTURE_INVALID: aucun dossier OE trouvé")
