import subprocess


def test_orchestrator_help_exits_zero():
    result = subprocess.run(
        [".venv/bin/python", "-m", "src.orchestrator", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--modes" in result.stdout
