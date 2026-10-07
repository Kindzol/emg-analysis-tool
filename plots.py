import matplotlib.pyplot as plt
import pyqtgraph as pg

pg.setConfigOption('background', 'w')
pg.setConfigOption('foreground', 'k')

plt.rcParams.update({
    "text.usetex": False,
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "figure.dpi": 125,
    "axes.spines.top": True,
    "axes.spines.right": True,
})

# raw vs filtered
def plot_raw_vs_filtered_interactive(emg):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("raw vs filtered")

    samples = emg["sample"].values
    raw = emg["emg value"].values
    filtered = emg["emg filtered"].values

    p1 = win.addPlot(row=0, col=0, title="raw EMG signal")
    p1.setLabel('left', 'amplitude', units='mV')
    p1.setLabel('bottom', 'sample number')
    p1.plot(samples, raw, pen=pg.mkPen(color='b', width=0.8))

    p2 = win.addPlot(row=1, col=0, title="filtered EMG signal (bandpass 20-450 Hz + notch 50 Hz)")
    p2.setLabel('left', 'amplitude', units='mV')
    p2.setLabel('bottom', 'sample number')
    p2.plot(samples, filtered, pen=pg.mkPen(color='r', width=0.8))

    p2.setXLink(p1)
    return win

def plot_raw_vs_filtered(emg):
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    axes[0].plot(emg["sample"], emg["emg value"], linewidth=0.5, color="blue")
    axes[0].set_title("raw EMG signal")
    axes[0].set_ylabel("amplitude [mV]")
    axes[0].set_xlabel("sample number")
    axes[0].tick_params(labelbottom=True)

    axes[1].plot(emg["sample"], emg["emg filtered"], linewidth=0.5, color="red")
    axes[1].set_title("filtered EMG signal (bandpass 20-450 Hz + notch 50 Hz)")
    axes[1].set_ylabel("amplitude [mV]")
    axes[1].set_xlabel("sample number")

    plt.tight_layout()
    return fig

# onset detection

def plot_onset_detection(emg):
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    axes[0].plot(emg["sample"], emg["emg filtered"], linewidth=0.5, color="red", label="filtered EMG")
    axes[0].fill_between(emg["sample"], emg["emg filtered"].min(), emg["emg filtered"].max(),
                         where=emg["active trimmed"] == 1,alpha=0.2, color="red", label="detected active")
    axes[0].set_title("EMG signal with detected onsets")
    axes[0].set_ylabel("amplitude [mV]")
    axes[0].set_xlabel("sample number")
    axes[0].legend(fontsize=9)
    axes[0].tick_params(labelbottom=True)

    axes[1].plot(emg["sample"], emg["emg rms"], linewidth=1, color="blue", label="RMS envelope")
    axes[1].axhline(y=emg["threshold"].iloc[0], color="red", linewidth=1, linestyle="--", label="threshold")
    axes[1].set_title("RMS envelope and threshold")
    axes[1].set_ylabel("amplitude [mV]")
    axes[1].set_xlabel("sample number")
    axes[1].legend(fontsize=9)

    plt.tight_layout()
    return fig

# parameters- time
def plot_time_domain(emg, features_df):
    fig, axes = plt.subplots(5, 1, figsize=(10, 11))

    axes[0].plot(emg["sample"], emg["emg filtered"], linewidth=0.5, color="red", label="filtered EMG")
    axes[0].fill_between(emg["sample"],
                         emg["emg filtered"].min(),
                         emg["emg filtered"].max(),
                         where=emg["active trimmed"] == 1,
                         alpha=0.2, color="red", label="detected active")
    axes[0].set_title("EMG signal with detected onsets")
    axes[0].set_ylabel("amplitude [mV]")
    axes[0].set_xlabel("sample number")
    axes[0].legend(fontsize=9)

    features_to_plot = ["RMS", "MAV", "ZCR", "WL"]
    colors = ["darkorange", "green", "purple", "royalblue"]
    ylabels = ["amplitude [mV]", "amplitude [mV]", "rate [crossings/sample]", "amplitude [mV]"]

    for i, (feature, color, ylabel) in enumerate(zip(features_to_plot, colors, ylabels)):
        ax = axes[i + 1]
        ax.plot(features_df["contraction id"], features_df[feature], marker="o", linewidth=1.5, markersize=5, color=color)
        ax.set_title(f"{feature} per contraction")
        ax.set_ylabel(ylabel)
        ax.set_xlabel("contraction id")
        ax.set_xticks(features_df["contraction id"])
        ax.grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("Time domain parameters", fontsize=14)
    plt.tight_layout()
    return fig

# parameters- frequency

def plot_frequency_domain(emg, features_df):
    fig, axes = plt.subplots(3, 1, figsize=(10, 7))

    axes[0].plot(emg["sample"], emg["emg filtered"], linewidth=0.5, color="red", label="filtered EMG")
    axes[0].fill_between(emg["sample"],
                         emg["emg filtered"].min(),
                         emg["emg filtered"].max(),
                         where=emg["active trimmed"] == 1,
                         alpha=0.2, color="red", label="detected active")
    axes[0].set_title("EMG signal with detected onsets")
    axes[0].set_ylabel("amplitude [mV]")
    axes[0].set_xlabel("sample number")
    axes[0].legend(fontsize=9)

    for i, (feature, color) in enumerate([("MNF", "crimson"), ("MDF", "teal")]):
        ax = axes[i + 1]
        ax.plot(features_df["contraction id"], features_df[feature],
                marker="o", linewidth=1.5, markersize=5, color=color)
        ax.set_title(f"{feature} per contraction")
        ax.set_ylabel("frequency [Hz]")
        ax.set_xlabel("contraction id")
        ax.set_xticks(features_df["contraction id"])
        ax.grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("Frequency domain parameters", fontsize=14)
    plt.tight_layout()
    return fig

# rectified

def rectified_emg(emg):
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(emg["sample"], emg["emg rectified"], linewidth=0.5, color="red", label="rectified EMG")
    ax.set_title("Rectified EMG signal")
    ax.set_ylabel("amplitude [mV]")
    ax.set_xlabel("sample number")
    ax.legend(fontsize=9)
    plt.tight_layout()
    return fig
    