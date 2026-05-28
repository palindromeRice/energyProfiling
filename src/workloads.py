def hotspot_command(duration: int, ssid: str, password: str, iface: str, iperf_port: int) -> str:
    return f"bash scripts/run_hotspot_workload.sh --duration {duration} --ssid {ssid} --password {password} --iface {iface} --iperf-port {iperf_port}"


def video_command(duration: int, input_path: str, bitrate: str, fps: int, target: str, port: int) -> str:
    return f"bash scripts/run_video_workload.sh --duration {duration} --input {input_path} --bitrate {bitrate} --fps {fps} --target {target} --port {port}"
