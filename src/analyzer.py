def compute_delta_vs_baseline(mode_avg_power: float, baseline_avg_power: float) -> float:
    return ((mode_avg_power - baseline_avg_power) / baseline_avg_power) * 100.0


def summarize_mode(mode: str, measurement_source: str, df):
    avg_power = float(df["power_w"].mean())
    energy_total = float(df["delta_energy_j"].sum())
    duration_s = float(df["delta_time_s"].sum())
    return {
        "mode": mode,
        "avg_power_w": avg_power,
        "energy_per_min_j": energy_total / (duration_s / 60.0),
        "measurement_source": measurement_source,
    }
