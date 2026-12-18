"""Resolve the frozen configuration inside an isolated run directory."""
import json
import os
from pathlib import Path


def config():
    directory = Path(__file__).resolve().parent
    active = os.environ.get("SMAP_EXPERIMENT", "microbiome")
    if active not in ("simulation", "microbiome", "energy"):
        raise ValueError(f"Unknown experiment {active}")
    frozen = directory / "experiment-settings.json"
    if frozen.is_file():
        return json.loads(frozen.read_text(encoding="utf-8"))[active]
    import yaml
    file = directory.parents[1] / "config" / (active + ".yaml")
    return yaml.safe_load(file.read_text(encoding="utf-8"))


CFG = config()


def half_lives(half):
    """Zero denotes infinite half-life. Preserve the original search order."""
    if isinstance(half, (list, tuple)):
        return half
    return (0.0, half)
