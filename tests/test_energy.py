from src.energy import compute_sample, choose_measurement_source


def test_compute_sample_rapl_math():
    sample = compute_sample(prev_energy_uj=1_000_000, curr_energy_uj=1_500_000, delta_time_s=1.0)
    assert sample["delta_energy_j"] == 0.5
    assert sample["power_w"] == 0.5


def test_choose_source_falls_back_to_upower(monkeypatch):
    monkeypatch.setattr("src.energy.rapl_available", lambda: False)
    monkeypatch.setattr("src.energy.upower_available", lambda: True)
    assert choose_measurement_source() == "upower"
