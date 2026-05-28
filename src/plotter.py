import matplotlib.pyplot as plt
import pandas as pd


def write_energy_comparison_plot(summary_df, out_path):
    plt.figure()
    plt.bar(summary_df["mode"], summary_df["energy_per_min_j"])
    plt.ylabel("Energy per min (J)")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def write_power_timeseries_plot(raw_csv_paths: list, out_path):
    plt.figure()
    for p in raw_csv_paths:
        df = pd.read_csv(p)
        if "power_w" in df.columns:
            plt.plot(df.index, df["power_w"], label=p.stem)
    plt.xlabel("Sample")
    plt.ylabel("Power (W)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
