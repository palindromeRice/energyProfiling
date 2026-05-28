import json
from pathlib import Path

import pandas as pd


def compute_delta_vs_baseline(mode_avg_power: float, baseline_avg_power: float) -> float:
    if baseline_avg_power == 0:
        return 0.0
    return ((mode_avg_power - baseline_avg_power) / baseline_avg_power) * 100.0


def summarize_mode(mode: str, measurement_source: str, df):
    avg_power = float(df["power_w"].mean())
    energy_total = float(df["delta_energy_j"].sum())
    duration_s = float(df["delta_time_s"].sum())
    return {
        "mode": mode,
        "avg_power_w": avg_power,
        "energy_per_min_j": energy_total / (duration_s / 60.0) if duration_s > 0 else 0.0,
        "measurement_source": measurement_source,
    }


def analyze_run(raw_dir: Path, summary_dir: Path, modes: list[str]):
    summaries = []
    for mode in modes:
        df = pd.read_csv(raw_dir / f"{mode}.csv")
        src = str(df["measurement_source"].dropna().iloc[0]) if not df.empty else "unknown"
        summaries.append(summarize_mode(mode, src, df))

    baseline = next((x for x in summaries if x["mode"] == "idle"), None)
    baseline_power = baseline["avg_power_w"] if baseline else 0.0
    for row in summaries:
        row["delta_vs_baseline_pct"] = compute_delta_vs_baseline(row["avg_power_w"], baseline_power)

    summary_df = pd.DataFrame(summaries)
    summary_dir.mkdir(parents=True, exist_ok=True)
    (summary_dir / "mode_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    summary_df.to_csv(summary_dir / "final_table.csv", index=False)
    return summary_df
