# Energy Profiling: Hotspot vs Wireless CarPlay

## Purpose
This project compares relative energy impact of two navigation delivery paths:
- `phone_hotspot_maps`
- `carplay_wireless_maps`

It is an experiment framework for repeatable comparison, not a lab-grade power meter.

## Modes
- `idle`
- `phone_hotspot_maps`
- `carplay_wireless_maps`
- legacy: `hotspot`, `video`

## Measurement Sources
Selection order:
1. `rapl` (Intel energy counter)
2. `upower` (battery energy-rate)
3. `proxy_estimate` (CPU + network activity model)

Summary metrics per mode:
- `avg_power_w`
- `energy_per_min_j`
- `delta_vs_baseline_pct`
- `measurement_source`

## Architecture
- `src/orchestrator.py`: CLI, preflight, run lifecycle
- `src/collector.py`: 1 Hz sampling and per-sample energy math
- `src/energy.py`: source readers and usability checks
- `src/analyzer.py`: summaries and baseline deltas
- `src/plotter.py`: plots
- `scripts/`: workload runners

## Outputs
Each run writes:
- `output/runs/<timestamp>/raw/<mode>.csv`
- `output/runs/<timestamp>/summary/mode_summary.json`
- `output/runs/<timestamp>/summary/final_table.csv`
- `output/runs/<timestamp>/plots/power_timeseries.png`
- `output/runs/<timestamp>/plots/energy_comparison.png`

## Interpretation
- `rapl`/valid `upower`: closer to real platform behavior.
- `proxy_estimate`: relative trend signal only.
- Cross-machine comparisons are not reliable without calibration.

## Current Limitations
- On many cloud VMs, real power sources are unavailable (`rapl` missing and `upower` battery data inaccessible), so runs fall back to `proxy_estimate`.
- `proxy_estimate` is useful for relative trend testing only; it is not physical watt/joule measurement.
- Scenario mode behavior is modeled by host-side workload proxies, not direct phone battery telemetry.

## Status
Framework, workloads, summaries, plots, and strict source preflight (`--require-nonzero-source`) are implemented.
