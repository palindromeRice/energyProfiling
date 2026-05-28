from datetime import datetime, timezone
import csv
import time

from src.energy import choose_measurement_source, read_rapl_energy_uj, read_upower_power_w


COLUMNS = [
    "ts_iso", "mode", "measurement_source", "energy_uj", "delta_energy_j", "delta_time_s", "power_w",
    "cpu_user_pct", "cpu_system_pct", "cpu_idle_pct", "net_rx_bytes_s", "net_tx_bytes_s",
    "wifi_station_count", "wifi_signal_dbm", "temp_c",
]


def _read_cpu_busy_ratio() -> float:
    with open("/proc/stat", "r", encoding="utf-8") as f:
        parts = f.readline().split()
    vals = [int(x) for x in parts[1:8]]
    idle = vals[3] + vals[4]
    total = sum(vals)
    return 0.0 if total <= 0 else 1.0 - (idle / total)


def _read_cpu_times() -> tuple[int, int]:
    with open("/proc/stat", "r", encoding="utf-8") as f:
        parts = f.readline().split()
    vals = [int(x) for x in parts[1:8]]
    idle = vals[3] + vals[4]
    total = sum(vals)
    return idle, total


def _read_net_bytes() -> tuple[int, int]:
    rx = 0
    tx = 0
    with open("/proc/net/dev", "r", encoding="utf-8") as f:
        for line in f.readlines()[2:]:
            if ":" not in line:
                continue
            iface, data = line.split(":", 1)
            iface = iface.strip()
            if iface == "lo":
                continue
            parts = data.split()
            rx += int(parts[0])
            tx += int(parts[8])
    return rx, tx


def collect_mode(duration: int, interval: int, mode: str, out_csv):
    measurement_source = choose_measurement_source()
    samples = max(1, int(duration / max(1, interval)))
    prev_energy_uj = read_rapl_energy_uj() if measurement_source == "rapl" else None
    prev_cpu_busy = _read_cpu_busy_ratio()
    prev_idle, prev_total = _read_cpu_times()
    prev_rx, prev_tx = _read_net_bytes()
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for _ in range(samples):
            delta_time_s = float(interval)
            cpu_pct = 0.0
            rx_s = 0.0
            tx_s = 0.0
            if measurement_source == "rapl":
                curr = read_rapl_energy_uj()
                delta_energy_j = max(0.0, (curr - (prev_energy_uj or curr)) / 1_000_000)
                power_w = delta_energy_j / delta_time_s if delta_time_s > 0 else 0.0
                prev_energy_uj = curr
                energy_uj = curr
            else:
                power_w = read_upower_power_w()
                if power_w <= 0.0:
                    # Proxy fallback for relative comparisons on hosts without usable RAPL/battery metrics.
                    curr_cpu_busy = _read_cpu_busy_ratio()
                    cpu_pct = max(0.0, curr_cpu_busy * 100.0)
                    prev_cpu_busy = curr_cpu_busy
                    curr_idle, curr_total = _read_cpu_times()
                    curr_rx, curr_tx = _read_net_bytes()
                    d_total = max(1, curr_total - prev_total)
                    d_idle = max(0, curr_idle - prev_idle)
                    cpu_util_pct = max(0.0, min(100.0, (1.0 - (d_idle / d_total)) * 100.0))
                    rx_s = max(0.0, (curr_rx - prev_rx) / delta_time_s)
                    tx_s = max(0.0, (curr_tx - prev_tx) / delta_time_s)
                    net_mb_s = (rx_s + tx_s) / (1024 * 1024)
                    power_w = 4.5 + (cpu_util_pct * 0.08) + (net_mb_s * 1.2)
                    prev_idle, prev_total = curr_idle, curr_total
                    prev_rx, prev_tx = curr_rx, curr_tx
                    measurement_source = "proxy_estimate"
                delta_energy_j = power_w * delta_time_s
                energy_uj = ""
            writer.writerow({
                "ts_iso": datetime.now(timezone.utc).isoformat(),
                "mode": mode,
                "measurement_source": measurement_source,
                "energy_uj": energy_uj,
                "delta_energy_j": delta_energy_j,
                "delta_time_s": delta_time_s,
                "power_w": power_w,
                "cpu_user_pct": cpu_pct if measurement_source == "proxy_estimate" else 0.0,
                "cpu_system_pct": 0.0,
                "cpu_idle_pct": max(0.0, 100.0 - cpu_pct) if measurement_source == "proxy_estimate" else 100.0,
                "net_rx_bytes_s": rx_s if measurement_source == "proxy_estimate" else 0.0,
                "net_tx_bytes_s": tx_s if measurement_source == "proxy_estimate" else 0.0,
                "wifi_station_count": "",
                "wifi_signal_dbm": "",
                "temp_c": "",
            })
            if samples > 1:
                time.sleep(interval)
