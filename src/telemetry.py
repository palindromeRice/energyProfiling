def parse_mpstat_idle_to_cpu_split(line: str) -> dict:
    parts = line.split()
    return {
        "cpu_user_pct": float(parts[-3]),
        "cpu_system_pct": float(parts[-2]),
        "cpu_idle_pct": float(parts[-1]),
    }
