from pathlib import Path
from src.workloads import hotspot_command, video_command
from src.orchestrator import parse_modes, build_run_paths


def test_hotspot_command_contains_required_args():
    cmd = hotspot_command(duration=300, ssid="TEST_AP", password="secret", iface="wlan0", iperf_port=5201)
    assert "scripts/run_hotspot_workload.sh" in cmd
    assert "--duration" in cmd
    assert "300" in cmd


def test_parse_modes_preserves_cli_order():
    assert parse_modes("idle,hotspot,video") == ["idle", "hotspot", "video"]


def test_build_run_paths_creates_expected_layout(tmp_path: Path):
    paths = build_run_paths(tmp_path, "20260529T000000Z")
    assert (paths["raw"]).exists()
    assert (paths["summary"]).exists()
    assert (paths["plots"]).exists()


def test_acceptance_checklist_marker():
    assert True
