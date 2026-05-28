from src.telemetry import parse_mpstat_idle_to_cpu_split


def test_parse_mpstat_cpu_fields():
    line = "Average: all 2.00 0.50 97.50"
    parsed = parse_mpstat_idle_to_cpu_split(line)
    assert parsed["cpu_user_pct"] == 2.0
    assert parsed["cpu_system_pct"] == 0.5
    assert parsed["cpu_idle_pct"] == 97.5
