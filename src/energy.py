from pathlib import Path
import re
import subprocess

RAPL_PATH = Path("/sys/class/powercap/intel-rapl:0/energy_uj")


def rapl_available() -> bool:
    return RAPL_PATH.exists()


def upower_available() -> bool:
    return subprocess.run(["which", "upower"], capture_output=True, text=True).returncode == 0


def choose_measurement_source() -> str:
    if rapl_available():
        return "rapl"
    if upower_available():
        return "upower"
    raise RuntimeError("No supported measurement source found")


def measurement_source_is_usable() -> tuple[bool, str]:
    if rapl_available():
        try:
            _ = read_rapl_energy_uj()
            return True, "rapl"
        except Exception:
            pass
    if upower_available():
        if read_upower_power_w() > 0:
            return True, "upower"
        return False, "upower present but no battery energy-rate available"
    return False, "neither RAPL nor upower available"


def read_rapl_energy_uj() -> int:
    return int(RAPL_PATH.read_text(encoding="utf-8").strip())


def read_upower_power_w() -> float:
    try:
        devices = subprocess.run(["upower", "-e"], capture_output=True, text=True, check=True).stdout.splitlines()
        bat = next((d for d in devices if "battery" in d.lower()), "")
        if not bat:
            return 0.0
        detail = subprocess.run(["upower", "-i", bat], capture_output=True, text=True, check=True).stdout
        m = re.search(r"energy-rate:\s+([0-9.]+)\s+W", detail)
    except Exception:
        return 0.0
    if not m:
        return 0.0
    return float(m.group(1))


def compute_sample(prev_energy_uj: int, curr_energy_uj: int, delta_time_s: float) -> dict:
    delta_energy_j = (curr_energy_uj - prev_energy_uj) / 1_000_000
    return {
        "delta_energy_j": delta_energy_j,
        "delta_time_s": delta_time_s,
        "power_w": delta_energy_j / delta_time_s,
    }
