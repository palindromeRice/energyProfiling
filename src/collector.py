from datetime import datetime, timezone
import csv


COLUMNS = [
    "ts_iso", "mode", "measurement_source", "energy_uj", "delta_energy_j", "delta_time_s", "power_w",
    "cpu_user_pct", "cpu_system_pct", "cpu_idle_pct", "net_rx_bytes_s", "net_tx_bytes_s",
    "wifi_station_count", "wifi_signal_dbm", "temp_c",
]


def collect_mode(duration: int, interval: int, mode: str, out_csv):
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerow({
            "ts_iso": datetime.now(timezone.utc).isoformat(),
            "mode": mode,
            "measurement_source": "rapl",
            "energy_uj": "",
            "delta_energy_j": 0.0,
            "delta_time_s": float(interval),
            "power_w": 0.0,
            "cpu_user_pct": 0.0,
            "cpu_system_pct": 0.0,
            "cpu_idle_pct": 100.0,
            "net_rx_bytes_s": 0.0,
            "net_tx_bytes_s": 0.0,
            "wifi_station_count": "",
            "wifi_signal_dbm": "",
            "temp_c": "",
        })
