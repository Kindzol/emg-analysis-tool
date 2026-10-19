import numpy as np
import matplotlib.pyplot as plt
import pyqtgraph as pg
from config import FS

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

def _add_active_regions(plot_item, samples, active_trimmed):
    diff = np.diff(np.pad(active_trimmed.astype(int), (1, 1), 'constant'))
    starts = np.where(diff == 1)[0]
    ends = np.where(diff == -1)[0]

    for s, e in zip(starts, ends):
        if s < len(samples) and e <= len(samples):
            x_start = samples[s]
            x_end = samples[min(e - 1, len(samples) - 1)]
            region = pg.LinearRegionItem(
                values=[x_start, x_end],
                orientation=pg.LinearRegionItem.Vertical,
                brush=pg.mkBrush(255, 0, 0, 50),
                pen=pg.mkPen(color=(255, 0, 0, 100), width=0.5),
                movable=False
            )
            plot_item.addItem(region)


# Raw vs Filtered

def plot_raw_vs_filtered_interactive(emg):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("raw vs filtered")

    samples = emg["sample"].values

    raw_v = emg["emg value"].values / 1000.0 # conversion from mV to V for interactive plots
    filtered_v = emg["emg filtered"].values / 1000.0

    p1 = win.addPlot(row=0, col=0, title="Raw EMG signal")
    p1.setLabel('left', 'amplitude', units='V')
    p1.setLabel('bottom', 'sample number')
    p1.plot(samples, raw_v, pen=pg.mkPen(color='b', width=0.8))

    p2 = win.addPlot(row=1, col=0, title="Filtered EMG signal (bandpass 20-450 Hz + notch 50 Hz)")
    p2.setLabel('left', 'amplitude', units='V')
    p2.setLabel('bottom', 'sample number')
    p2.plot(samples, filtered_v, pen=pg.mkPen(color='r', width=0.8))

    p2.setXLink(p1)
    return win

def plot_raw_vs_filtered(emg):
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    axes[0].plot(emg["sample"], emg["emg value"], linewidth=0.5, color="blue")
    axes[0].set_title("Raw EMG signal")
    axes[0].set_ylabel("amplitude [mV]")
    axes[0].set_xlabel("sample number")
    axes[0].tick_params(labelbottom=True)

    axes[1].plot(emg["sample"], emg["emg filtered"], linewidth=0.5, color="red")
    axes[1].set_title("Filtered EMG signal (bandpass 20-450 Hz + notch 50 Hz)")
    axes[1].set_ylabel("amplitude [mV]")
    axes[1].set_xlabel("sample number")

    plt.tight_layout()
    return fig

# Rectified EMG

def rectified_emg_interactive(emg):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("rectified EMG")

    samples = emg["sample"].values
    filtered_v = emg["emg filtered"].values / 1000.0
    rectified_v = emg["emg rectified"].values / 1000.0

    p1 = win.addPlot(row=0, col=0, title="Filtered EMG signal")
    p1.setLabel('left', 'amplitude', units='V')
    p1.setLabel('bottom', 'sample number')
    p1.plot(samples, filtered_v, pen=pg.mkPen(color='r', width=0.8))

    p2 = win.addPlot(row=1, col=0, title="Rectified EMG signal")
    p2.setLabel('left', 'amplitude', units='V')
    p2.setLabel('bottom', 'sample number')
    p2.plot(samples, rectified_v, pen=pg.mkPen(color='darkred', width=0.8))

    p2.setXLink(p1)
    return win


def rectified_emg(emg):
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    axes[0].plot(emg["sample"], emg["emg filtered"], linewidth=0.5, color="red", label="filtered EMG")
    axes[0].set_title("Filtered EMG signal")
    axes[0].set_ylabel("amplitude [mV]")
    axes[0].set_xlabel("sample number")
    axes[0].legend(fontsize=9)
    axes[0].tick_params(labelbottom=True)

    axes[1].plot(emg["sample"], emg["emg rectified"], linewidth=0.5, color="darkred", label="rectified EMG")
    axes[1].set_title("Rectified EMG signal")
    axes[1].set_ylabel("amplitude [mV]")
    axes[1].set_xlabel("sample number")
    axes[1].legend(fontsize=9)

    plt.tight_layout()
    return fig

# Onset Detection

def plot_onset_detection_interactive(emg):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("onset detection")

    samples = emg["sample"].values
    filtered_v = emg["emg filtered"].values / 1000.0
    rms_v = emg["emg rms"].values / 1000.0
    threshold_v = emg["threshold"].iloc[0] / 1000.0

    p1 = win.addPlot(row=0, col=0, title="EMG signal with detected onsets")
    p1.setLabel('left', 'amplitude', units='V')
    p1.setLabel('bottom', 'sample number')
    p1.plot(samples, filtered_v, pen=pg.mkPen(color='r', width=0.8), name="filtered EMG")

    if "active trimmed" in emg.columns:
        _add_active_regions(p1, samples, emg["active trimmed"].values)

    p2 = win.addPlot(row=1, col=0, title="RMS envelope and threshold")
    p2.setLabel('left', 'amplitude', units='V')
    p2.setLabel('bottom', 'sample number')
    p2.plot(samples, rms_v, pen=pg.mkPen(color='b', width=1.0), name="RMS envelope")

    thresh_line = pg.InfiniteLine(pos=threshold_v, angle=0, pen=pg.mkPen(color='r', width=1, style=pg.QtCore.Qt.PenStyle.DashLine))
    p2.addItem(thresh_line)

    p2.setXLink(p1)
    return win


def plot_onset_detection(emg):
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    axes[0].plot(emg["sample"], emg["emg filtered"], linewidth=0.5, color="red", label="filtered EMG")
    axes[0].fill_between(emg["sample"], emg["emg filtered"].min(), emg["emg filtered"].max(),
                         where=emg["active trimmed"] == 1, alpha=0.2, color="red", label="detected active")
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

# Time Domain

def plot_time_domain_interactive(emg, features_df):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("Time domain parameters")

    samples = emg["sample"].values
    filtered_v = emg["emg filtered"].values / 1000.0

    p0 = win.addPlot(row=0, col=0, title="EMG signal with detected onsets")
    p0.setLabel('left', 'amplitude', units='V')
    p0.setLabel('bottom', 'sample number')
    p0.plot(samples, filtered_v, pen=pg.mkPen(color='r', width=0.8))

    if "active trimmed" in emg.columns:
        _add_active_regions(p0, samples, emg["active trimmed"].values)

    # also dividing the parameters by 1000 to convert from mV to V for interactive plots
    features_to_plot = [
        ("RMS", "V", features_df["RMS"].values / 1000.0),
        ("MAV", "V", features_df["MAV"].values / 1000.0),
        ("ZCR", "crossings/sample", features_df["ZCR"].values),
        ("WL", "V", features_df["WL"].values / 1000.0)
    ]
    colors = ['#ff8c00', 'g', '#800080', '#4169e1']

    cid = features_df["contraction id"].values
    feature_plots = []

    for i, ((feature, unit, values), color) in enumerate(zip(features_to_plot, colors)):
        p = win.addPlot(row=i + 1, col=0, title=f"{feature} per contraction")
        if unit == "V":
            p.setLabel('left', feature, units='V')
        else:
            p.setLabel('left', unit)
        p.setLabel('bottom', 'contraction id')
        p.plot(cid, values, pen=pg.mkPen(color=color, width=1.5), symbol='o', symbolSize=6, symbolBrush=color)
        p.showGrid(x=True, y=True, alpha=0.4)
        feature_plots.append(p)

    # link the x-axis of all feature plots to the first one
    for p in feature_plots[1:]:
        p.setXLink(feature_plots[0])

    win.ci.layout.setRowStretchFactor(0, 2)

    return win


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


# Frequency Domain

def plot_frequency_domain_interactive(emg, features_df):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("Frequency domain parameters")

    samples = emg["sample"].values
    filtered_v = emg["emg filtered"].values / 1000.0

    p0 = win.addPlot(row=0, col=0, title="EMG signal with detected onsets")
    p0.setLabel('left', 'amplitude', units='V')
    p0.setLabel('bottom', 'sample number')
    p0.plot(samples, filtered_v, pen=pg.mkPen(color='r', width=0.8))

    if "active trimmed" in emg.columns:
        _add_active_regions(p0, samples, emg["active trimmed"].values)

    cid = features_df["contraction id"].values

    p1 = win.addPlot(row=1, col=0, title="MNF per contraction")
    p1.setLabel('left', 'MNF', units='Hz')
    p1.setLabel('bottom', 'contraction id')
    p1.plot(cid, features_df["MNF"].values, pen=pg.mkPen(color='#dc143c', width=1.5), symbol='o', symbolSize=6, symbolBrush='#dc143c')
    p1.showGrid(x=True, y=True, alpha=0.4)

    p2 = win.addPlot(row=2, col=0, title="MDF per contraction")
    p2.setLabel('left', 'MDF', units='Hz')
    p2.setLabel('bottom', 'contraction id')
    p2.plot(cid, features_df["MDF"].values, pen=pg.mkPen(color='#008080', width=1.5), symbol='o', symbolSize=6, symbolBrush='#008080')
    p2.showGrid(x=True, y=True, alpha=0.4)

    p2.setXLink(p1)

    win.ci.layout.setRowStretchFactor(0, 2)

    return win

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


# second screen with comparing two files
def plot_compare_signals_and_ensemble_averaging_interactive(emg_a, emg_b, profile_a, profile_b):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("RMS & Ensemble Averaging")

    # RMS Overlay
    p1 = win.addPlot(row=0, col=0, title="RMS Envelope Comparison (Time Domain)")
    p1.setLabel('left', 'amplitude', units='V')
    p1.setLabel('bottom', 'time', units='s')
    p1.addLegend()
    p1.showGrid(x=True, y=True, alpha=0.3)

    if emg_a is not None and "emg rms" in emg_a.columns:
        time_a = emg_a["sample"].values / FS
        rms_a_v = emg_a["emg rms"].values / 1000.0
        p1.plot(time_a, rms_a_v, pen=pg.mkPen(color='b', width=1.5), name="File A")

    if emg_b is not None and "emg rms" in emg_b.columns:
        time_b = emg_b["sample"].values / FS
        rms_b_v = emg_b["emg rms"].values / 1000.0
        p1.plot(time_b, rms_b_v, pen=pg.mkPen(color='r', width=1.5), name="File B")

    # Ensemble Averaging
    p2 = win.addPlot(row=1, col=0, title="Ensemble Averaged Profiles (Normalized 0-100%)")
    p2.setLabel('left', 'amplitude', units='V')
    p2.setLabel('bottom', 'contraction progress (%)')
    p2.addLegend()
    p2.showGrid(x=True, y=True, alpha=0.3)

    if profile_a is not None:
        x_a = profile_a["x_common"]
        mean_a_v = profile_a["mean"] / 1000.0
        p2.plot(x_a, mean_a_v, pen=pg.mkPen(color='b', width=2.5), name="File A (Mean Profile)")

    if profile_b is not None:
        x_b = profile_b["x_common"]
        mean_b_v = profile_b["mean"] / 1000.0
        p2.plot(x_b, mean_b_v, pen=pg.mkPen(color='r', width=2.5), name="File B (Mean Profile)")

    win.ci.layout.setSpacing(10)

    return win


def plot_compare_signals_and_ensemble_averaging(emg_a, emg_b, profile_a, profile_b):
    fig, axes = plt.subplots(2, 1, figsize=(10, 6))

    # RMS Overlay
    if emg_a is not None and "emg rms" in emg_a.columns:
        time_a = emg_a["sample"].values / FS
        axes[0].plot(time_a, emg_a["emg rms"], color='blue', linewidth=1.2, label='File A')

    if emg_b is not None and "emg rms" in emg_b.columns:
        time_b = emg_b["sample"].values / FS
        axes[0].plot(time_b, emg_b["emg rms"], color='red', linewidth=1.2, label='File B')

    axes[0].set_title("RMS Envelope Comparison (Time Domain)")
    axes[0].set_ylabel("amplitude [mV]")
    axes[0].set_xlabel("time [s]")
    axes[0].legend(loc="upper right")
    axes[0].grid(True, linestyle="--", alpha=0.3)

    # Ensemble Averaging
    if profile_a is not None:
        axes[1].plot(profile_a["x_common"], profile_a["mean"], color='#1f77b4', linewidth=2.0, label='File A (Mean Profile)')

    if profile_b is not None:
        axes[1].plot(profile_b["x_common"], profile_b["mean"], color='#d62728', linewidth=2.0, label='File B (Mean Profile)')

    axes[1].set_title("Ensemble Averaged Profiles (Normalized 0-100%)")
    axes[1].set_ylabel("amplitude [mV]")
    axes[1].set_xlabel("contraction progress (%)")
    axes[1].legend(loc="upper right")
    axes[1].grid(True, linestyle="--", alpha=0.3)

    plt.tight_layout()
    return fig

def plot_compare_feature_trend_interactive(features_a, features_b, feature_name="RMS"):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle(f"Feature Trend ({feature_name})")

    unit_str = "Hz" if feature_name in ["MNF", "MDF"] else ("mV" if feature_name in ["RMS", "MAV", "WL"] else "")

    p = win.addPlot(title=f"Contraction-by-Contraction Trend: {feature_name}")
    p.setLabel('left', feature_name, units=unit_str)
    p.setLabel('bottom', 'contraction id')
    p.addLegend()
    p.showGrid(x=True, y=True, alpha=0.3)

    if features_a is not None and not features_a.empty and feature_name in features_a.columns:
        x_a = np.arange(1, len(features_a) + 1)
        y_a = features_a[feature_name].values
        p.plot(x_a, y_a, pen=pg.mkPen(color='b', width=2), symbol='o', symbolSize=6, symbolBrush='b', name="File A")

    if features_b is not None and not features_b.empty and feature_name in features_b.columns:
        x_b = np.arange(1, len(features_b) + 1)
        y_b = features_b[feature_name].values
        p.plot(x_b, y_b, pen=pg.mkPen(color='r', width=2), symbol='o', symbolSize=6, symbolBrush='r', name="File B")

    return win

def plot_compare_feature_trend(features_a, features_b, feature_name="RMS"):
    fig, ax = plt.subplots(figsize=(10, 4.5))

    unit_str = " [Hz]" if feature_name in ["MNF", "MDF"] else (" [mV]" if feature_name in ["RMS", "MAV", "WL"] else "")

    if features_a is not None and not features_a.empty and feature_name in features_a.columns:
        x_a = np.arange(1, len(features_a) + 1)
        ax.plot(x_a, features_a[feature_name].values, marker='o', linewidth=1.5, color='blue', label='File A')

    if features_b is not None and not features_b.empty and feature_name in features_b.columns:
        x_b = np.arange(1, len(features_b) + 1)
        ax.plot(x_b, features_b[feature_name].values, marker='o', linewidth=1.5, color='red', label='File B')

    ax.set_title(f"Contraction-by-Contraction Trend: {feature_name}")
    ax.set_xlabel("contraction id")
    ax.set_ylabel(f"{feature_name}{unit_str}")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    return fig

def plot_compare_onset_interactive(emg_a, emg_b):
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle("Onset Detection Comparison")

    p1 = win.addPlot(row=0, col=0, title="File A: EMG Signal and Active Contractions")
    p1.setLabel('left', 'amplitude', units='V')
    p1.setLabel('bottom', 'sample id')
    p1.showGrid(x=True, y=True, alpha=0.3)

    if emg_a is not None and "emg filtered" in emg_a.columns:
        samples_a = emg_a["sample"].values
        filt_a = emg_a["emg filtered"].values / 1000.0
        p1.plot(samples_a, filt_a, pen=pg.mkPen(color='b', width=0.8))

        if "active trimmed" in emg_a.columns:
            _add_active_regions(p1, samples_a, emg_a["active trimmed"].values)

    p2 = win.addPlot(row=1, col=0, title="File B: EMG Signal and Active Contractions")
    p2.setLabel('left', 'amplitude', units='V')
    p2.setLabel('bottom', 'sample id')
    p2.showGrid(x=True, y=True, alpha=0.3)

    if emg_b is not None and "emg filtered" in emg_b.columns:
        samples_b = emg_b["sample"].values
        filt_b = emg_b["emg filtered"].values / 1000.0
        p2.plot(samples_b, filt_b, pen=pg.mkPen(color='r', width=0.8))

        if "active trimmed" in emg_b.columns:
            _add_active_regions(p2, samples_b, emg_b["active trimmed"].values)

    p2.setXLink(p1)
    win.ci.layout.setSpacing(10)
    return win


def plot_compare_onset(emg_a, emg_b):
    fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)

    # File A
    if emg_a is not None and "emg filtered" in emg_a.columns:
        axes[0].plot(emg_a["sample"], emg_a["emg filtered"], linewidth=0.5, color="blue", label="File A filtered")
        if "active trimmed" in emg_a.columns:
            axes[0].fill_between(emg_a["sample"], emg_a["emg filtered"].min(), emg_a["emg filtered"].max(),
                                 where=emg_a["active trimmed"] == 1, alpha=0.2, color="red", label="File A active")
        axes[0].set_title("File A: EMG Signal with Detected Onsets")
        axes[0].set_ylabel("amplitude [mV]")
        axes[0].legend(fontsize=8, loc="upper right")
        axes[0].grid(True, linestyle="--", alpha=0.3)

    # File B
    if emg_b is not None and "emg filtered" in emg_b.columns:
        axes[1].plot(emg_b["sample"], emg_b["emg filtered"], linewidth=0.5, color="red", label="File B filtered")
        if "active trimmed" in emg_b.columns:
            axes[1].fill_between(emg_b["sample"], emg_b["emg filtered"].min(), emg_b["emg filtered"].max(),
                                 where=emg_b["active trimmed"] == 1, alpha=0.2, color="red", label="File B active")
        axes[1].set_title("File B: EMG Signal with Detected Onsets")
        axes[1].set_ylabel("amplitude [mV]")
        axes[1].set_xlabel("sample number")
        axes[1].legend(fontsize=8, loc="upper right")
        axes[1].grid(True, linestyle="--", alpha=0.3)

    plt.tight_layout()
    return fig
