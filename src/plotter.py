import matplotlib.pyplot as plt


def write_energy_comparison_plot(summary_df, out_path):
    plt.figure()
    plt.bar(summary_df["mode"], summary_df["energy_per_min_j"])
    plt.ylabel("Energy per min (J)")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
