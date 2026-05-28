import argparse
import shutil
from datetime import datetime, timezone
from pathlib import Path

from src.analyzer import analyze_run
from src.collector import collect_mode
from src.energy import measurement_source_is_usable
from src.plotter import write_energy_comparison_plot, write_power_timeseries_plot
from src.workloads import start_workload

VALID_MODES = {"idle", "hotspot", "video", "phone_hotspot_maps", "carplay_wireless_maps"}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config/experiment.yaml")
    p.add_argument("--modes", default="idle,phone_hotspot_maps,carplay_wireless_maps")
    p.add_argument("--duration", type=int, default=300)
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--output-dir", default="output")
    p.add_argument("--require-nonzero-source", action="store_true")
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


def preflight_for_modes(modes: list[str], require_nonzero_source: bool = False) -> None:
    required = {
        "idle": [],
        "hotspot": ["iperf3"],
        "video": ["ffmpeg"],
        "phone_hotspot_maps": ["iperf3"],
        "carplay_wireless_maps": ["ffmpeg"],
    }
    missing = []
    for mode in modes:
        for binary in required.get(mode, []):
            if shutil.which(binary) is None:
                missing.append(binary)
    if missing:
        raise RuntimeError(f"Missing required tools: {', '.join(sorted(set(missing)))}")
    if require_nonzero_source:
        ok, reason = measurement_source_is_usable()
        if not ok:
            raise RuntimeError(f"Measurement source not usable: {reason}")


def run_once(modes: list[str], duration: int, output_dir: Path):
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    paths = build_run_paths(output_dir, run_id)

    raw_paths = []
    for mode in modes:
        proc = start_workload(mode, duration)
        try:
            out_csv = paths["raw"] / f"{mode}.csv"
            collect_mode(duration=duration, interval=1, mode=mode, out_csv=out_csv)
            raw_paths.append(out_csv)
        finally:
            if proc is not None:
                proc.terminate()
                proc.wait(timeout=5)

    summary_df = analyze_run(paths["raw"], paths["summary"], modes)
    write_power_timeseries_plot(raw_paths, paths["plots"] / "power_timeseries.png")
    write_energy_comparison_plot(summary_df, paths["plots"] / "energy_comparison.png")
    return paths


def main():
    args = build_parser().parse_args()
    modes = parse_modes(args.modes)
    preflight_for_modes(modes, require_nonzero_source=args.require_nonzero_source)
    output_dir = Path(args.output_dir)
    for _ in range(args.repeats):
        run_once(modes=modes, duration=args.duration, output_dir=output_dir)


if __name__ == "__main__":
    main()
