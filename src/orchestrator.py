import argparse
from pathlib import Path

VALID_MODES = {"idle", "hotspot", "video"}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config/experiment.yaml")
    p.add_argument("--modes", default="idle,hotspot,video")
    p.add_argument("--duration", type=int, default=300)
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--output-dir", default="output")
    return p


def parse_modes(raw: str) -> list[str]:
    modes = [m.strip() for m in raw.split(",") if m.strip()]
    invalid = [m for m in modes if m not in VALID_MODES]
    if invalid:
        raise ValueError(f"Unsupported mode(s): {','.join(invalid)}")
    return modes


def build_run_paths(output_root: Path, run_id: str) -> dict:
    base = output_root / "runs" / run_id
    raw = base / "raw"
    summary = base / "summary"
    plots = base / "plots"
    raw.mkdir(parents=True, exist_ok=True)
    summary.mkdir(parents=True, exist_ok=True)
    plots.mkdir(parents=True, exist_ok=True)
    return {"base": base, "raw": raw, "summary": summary, "plots": plots}


if __name__ == "__main__":
    build_parser().parse_args()
