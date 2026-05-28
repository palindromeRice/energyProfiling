from pathlib import Path

RAPL_PATH = Path("/sys/class/powercap/intel-rapl:0/energy_uj")


def rapl_available() -> bool:
    return RAPL_PATH.exists()


def upower_available() -> bool:
    return True


def choose_measurement_source() -> str:
    if rapl_available():
        return "rapl"
    if upower_available():
        return "upower"
    raise RuntimeError("No supported measurement source found")


def compute_sample(prev_energy_uj: int, curr_energy_uj: int, delta_time_s: float) -> dict:
    delta_energy_j = (curr_energy_uj - prev_energy_uj) / 1_000_000
    return {
        "delta_energy_j": delta_energy_j,
        "delta_time_s": delta_time_s,
        "power_w": delta_energy_j / delta_time_s,
    }
