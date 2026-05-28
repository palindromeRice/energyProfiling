import subprocess


def hotspot_command(duration: int, ssid: str, password: str, iface: str, iperf_port: int) -> list[str]:
    return [
        "bash", "scripts/run_hotspot_workload.sh",
        "--duration", str(duration),
        "--ssid", ssid,
        "--password", password,
        "--iface", iface,
        "--iperf-port", str(iperf_port),
    ]


def video_command(duration: int, input_path: str, bitrate: str, fps: int, target: str, port: int) -> list[str]:
    return [
        "bash", "scripts/run_video_workload.sh",
        "--duration", str(duration),
        "--input", input_path,
        "--bitrate", bitrate,
        "--fps", str(fps),
        "--target", target,
        "--port", str(port),
    ]


def start_workload(mode: str, duration: int) -> subprocess.Popen | None:
    if mode == "hotspot":
        cmd = hotspot_command(duration, "TEST_AP", "testpass123", "wlan0", 5201)
    elif mode == "video":
        cmd = video_command(duration, "", "4M", 30, "127.0.0.1", 5000)
    else:
        return None
    return subprocess.Popen(cmd)
