from pathlib import Path
import pandas as pd
from src.analyzer import summarize_mode, compute_delta_vs_baseline
from src.plotter import write_energy_comparison_plot


def test_summarize_mode_computes_required_metrics():
    df = pd.DataFrame({"power_w": [1.0, 2.0], "delta_energy_j": [1.0, 1.0], "delta_time_s": [1.0, 1.0]})
    summary = summarize_mode(mode="idle", measurement_source="rapl", df=df)
    assert summary["avg_power_w"] == 1.5
    assert summary["energy_per_min_j"] == 60.0


def test_delta_vs_baseline():
    assert compute_delta_vs_baseline(12.0, 10.0) == 20.0


def test_plotter_writes_energy_comparison_png(tmp_path: Path):
    out = tmp_path / "energy_comparison.png"
    summary = pd.DataFrame([
        {"mode": "idle", "energy_per_min_j": 50.0},
        {"mode": "hotspot", "energy_per_min_j": 75.0},
    ])
    write_energy_comparison_plot(summary, out)
    assert out.exists()
