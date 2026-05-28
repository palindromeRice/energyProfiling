from pathlib import Path
import csv
from src.collector import collect_mode


def test_collect_mode_writes_required_columns(tmp_path: Path):
    out_csv = tmp_path / "idle.csv"
    collect_mode(duration=2, interval=1, mode="idle", out_csv=out_csv)
    rows = list(csv.DictReader(out_csv.open()))
    assert len(rows) >= 1
    required = {
        "ts_iso", "mode", "measurement_source", "energy_uj", "delta_energy_j", "delta_time_s", "power_w",
        "cpu_user_pct", "cpu_system_pct", "cpu_idle_pct", "net_rx_bytes_s", "net_tx_bytes_s",
        "wifi_station_count", "wifi_signal_dbm", "temp_c",
    }
    assert required.issubset(rows[0].keys())
