"""Matplotlib figures for EMG signals, features, comparisons, and fatigue."""

import numpy as np
import matplotlib.pyplot as plt
from config import FS
from processing import fit_robust_trend, compute_jasa_data

def _scale_mv(values):
    """Scale amplitudes to millivolts or microvolts for display."""
    arr = np.asarray(values)
    if len(arr) > 0 and np.nanmax(np.abs(arr)) < 1.0:
        return arr * 1000.0, "µV"
    return arr, "mV"

# single file

def plot_raw_vs_filtered(emg):
    """Plot raw and bandpass/notch-filtered EMG signals."""
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    raw_val, raw_u = _scale_mv(emg["emg value"])
    axes[0].plot(emg["sample"], raw_val, linewidth=0.5, color="blue")
    axes[0].set_title("Raw EMG signal")
    axes[0].set_ylabel(f"amplitude [{raw_u}]")
    axes[0].set_xlabel("sample number")
    axes[0].tick_params(labelbottom=True)

    filt_val, filt_u = _scale_mv(emg["emg filtered"])
    axes[1].plot(emg["sample"], filt_val, linewidth=0.5, color="red")
    axes[1].set_title("Filtered EMG signal (bandpass 20-450 Hz + notch 50 Hz)")
    axes[1].set_ylabel(f"amplitude [{filt_u}]")
    axes[1].set_xlabel("sample number")

    plt.tight_layout()
    return fig


def rectified_emg(emg):
    """Plot filtered and fully rectified EMG signals."""
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    filt_val, filt_u = _scale_mv(emg["emg filtered"])
    axes[0].plot(emg["sample"], filt_val, linewidth=0.5, color="red", label="filtered EMG")
    axes[0].set_title("Filtered EMG signal")
    axes[0].set_ylabel(f"amplitude [{filt_u}]")
    axes[0].set_xlabel("sample number")
    axes[0].legend(fontsize=9)
    axes[0].tick_params(labelbottom=True)

    rect_val, rect_u = _scale_mv(emg["emg rectified"])
    axes[1].plot(emg["sample"], rect_val, linewidth=0.5, color="darkred", label="rectified EMG")
    axes[1].set_title("Rectified EMG signal")
    axes[1].set_ylabel(f"amplitude [{rect_u}]")
    axes[1].set_xlabel("sample number")
    axes[1].legend(fontsize=9)

    plt.tight_layout()
    return fig


def plot_onset_detection(emg):
    """Plot filtered EMG activity and the RMS onset threshold."""
    fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)

    filt_val, filt_u = _scale_mv(emg["emg filtered"])
    axes[0].plot(emg["sample"], filt_val, linewidth=0.5, color="red", label="filtered EMG")
    axes[0].fill_between(emg["sample"], filt_val.min(), filt_val.max(),
                         where=emg["active trimmed"] == 1, alpha=0.2, color="red", label="detected active")
    axes[0].set_title("EMG signal with detected onsets")
    axes[0].set_ylabel(f"amplitude [{filt_u}]")
    axes[0].set_xlabel("sample number")
    axes[0].legend(fontsize=9)
    axes[0].tick_params(labelbottom=True)

    rms_val, rms_u = _scale_mv(emg["emg rms"])
    thresh_val = emg["threshold"].iloc[0] * (1000.0 if rms_u == "µV" else 1.0)
    axes[1].plot(emg["sample"], rms_val, linewidth=1, color="blue", label="RMS envelope")
    axes[1].axhline(y=thresh_val, color="red", linewidth=1, linestyle="--", label="threshold")
    axes[1].set_title("RMS envelope and threshold")
    axes[1].set_ylabel(f"amplitude [{rms_u}]")
    axes[1].set_xlabel("sample number")
    axes[1].legend(fontsize=9)

    plt.tight_layout()
    return fig


def plot_time_domain(emg, features_df):
    """Plot detected activity and time-domain features per contraction."""
    fig, axes = plt.subplots(5, 1, figsize=(10, 11))

    filt_val, filt_u = _scale_mv(emg["emg filtered"])
    axes[0].plot(emg["sample"], filt_val, linewidth=0.5, color="red", label="filtered EMG")
    axes[0].fill_between(emg["sample"],
                         filt_val.min(),
                         filt_val.max(),
                         where=emg["active trimmed"] == 1,
                         alpha=0.2, color="red", label="detected active")
    axes[0].set_title("EMG signal with detected onsets")
    axes[0].set_ylabel(f"amplitude [{filt_u}]")
    axes[0].set_xlabel("sample number")
    axes[0].legend(fontsize=9)

    features_to_plot = ["RMS", "MAV", "ZCR", "WL"]
    colors = ["darkorange", "green", "purple", "royalblue"]

    for i, (feature, color) in enumerate(zip(features_to_plot, colors)):
        ax = axes[i + 1]
        if feature in ["RMS", "MAV", "WL"]:
            vals, u = _scale_mv(features_df[feature])
            ylabel = f"amplitude [{u}]"
        else:
            vals = features_df[feature]
            ylabel = "rate [crossings/sample]"

        ax.plot(features_df["contraction id"], vals, linestyle="None", marker="o", markersize=6, color=color, markeredgecolor="black", markeredgewidth=0.5)
        ax.set_title(f"{feature} per contraction")
        ax.set_ylabel(ylabel)
        ax.set_xlabel("contraction id")
        ax.set_xticks(features_df["contraction id"])
        ax.grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("Time domain parameters", fontsize=14)
    plt.tight_layout()
    return fig

def plot_frequency_domain(emg, features_df):
    """Plot detected activity and frequency-domain features per contraction."""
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
                linestyle="None", marker="o", markersize=6, color=color, markeredgecolor="black", markeredgewidth=0.5)
        ax.set_title(f"{feature} per contraction")
        ax.set_ylabel("frequency [Hz]")
        ax.set_xlabel("contraction id")
        ax.set_xticks(features_df["contraction id"])
        ax.grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("Frequency domain parameters", fontsize=14)
    plt.tight_layout()
    return fig


# second screen

def plot_compare_signals_and_ensemble_averaging(emg_a, emg_b, profile_a, profile_b):
    """Plot RMS envelopes and ensemble profiles from two EMG files."""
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
        axes[1].plot(profile_a["x_common"], profile_a["mean"], color='blue', linewidth=2.0, label='File A (Mean Profile)')

    if profile_b is not None:
        axes[1].plot(profile_b["x_common"], profile_b["mean"], color='red', linewidth=2.0, label='File B (Mean Profile)')

    axes[1].set_title("Ensemble Averaged Profiles (Normalized 0-100%)")
    axes[1].set_ylabel("amplitude [mV]")
    axes[1].set_xlabel("contraction progress (%)")
    axes[1].legend(loc="upper right")
    axes[1].grid(True, linestyle="--", alpha=0.3)

    plt.tight_layout()
    return fig


def plot_compare_feature_trend(features_a, features_b, feature_name="RMS"):
    """Plot a selected feature across contractions for two EMG files."""
    fig, ax = plt.subplots(figsize=(10, 4.5))

    unit_str = " [Hz]" if feature_name in ["MNF", "MDF"] else (" [mV]" if feature_name in ["RMS", "MAV", "WL"] else "")

    if features_a is not None and not features_a.empty and feature_name in features_a.columns:
        x_a = np.arange(1, len(features_a) + 1)
        y_a = features_a[feature_name].values
        ax.plot(x_a, y_a, linestyle='--', linewidth=1.2, marker='o', markersize=6,
                color='blue', markeredgecolor='black', markeredgewidth=0.5, label='File A')

    if features_b is not None and not features_b.empty and feature_name in features_b.columns:
        x_b = np.arange(1, len(features_b) + 1)
        y_b = features_b[feature_name].values
        ax.plot(x_b, y_b, linestyle='--', linewidth=1.2, marker='o', markersize=6,
                color='red', markeredgecolor='black', markeredgewidth=0.5, label='File B')

    ax.set_title(f"Contraction-by-Contraction Values: {feature_name}")
    ax.set_xlabel("contraction id")
    ax.set_ylabel(f"{feature_name}{unit_str}")
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    return fig


def plot_compare_onset(emg_a, emg_b):
    """Plot detected onset regions for two EMG files."""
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


def plot_fatigue_spectral(df_fatigue):
    """Plot sliding-window MNF and MDF trends."""
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    t = df_fatigue["time"].values

    mnf = df_fatigue["MNF"].values
    s_mnf, line_mnf = fit_robust_trend(t, mnf)
    axes[0].plot(t, mnf, color='#dc143c', marker='o', markersize=3, linewidth=1.2, label='MNF')
    axes[0].plot(t, line_mnf, color='red', linestyle='--', label=f'Theil-Sen: {s_mnf:.3f} Hz/s')
    axes[0].set_title("Mean Frequency (MNF)")
    axes[0].set_ylabel("MNF [Hz]")
    axes[0].legend(loc="upper right")
    axes[0].grid(True, linestyle="--", alpha=0.4)

    mdf = df_fatigue["MDF"].values
    s_mdf, line_mdf = fit_robust_trend(t, mdf)
    axes[1].plot(t, mdf, color='#008080', marker='o', markersize=3, linewidth=1.2, label='MDF')
    axes[1].plot(t, line_mdf, color='red', linestyle='--', label=f'Theil-Sen: {s_mdf:.3f} Hz/s')
    axes[1].set_title("Median Frequency (MDF)")
    axes[1].set_ylabel("MDF [Hz]")
    axes[1].set_xlabel("time [s]")
    axes[1].legend(loc="upper right")
    axes[1].grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    return fig


def plot_fatigue_amplitude(df_fatigue):
    """Plot sliding-window RMS and MAV trends."""
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    t = df_fatigue["time"].values

    rms = df_fatigue["RMS"].values
    s_rms, line_rms = fit_robust_trend(t, rms)
    axes[0].plot(t, rms, color='#ff8c00', marker='o', markersize=3, linewidth=1.2, label='RMS')
    axes[0].plot(t, line_rms, color='red', linestyle='--', label=f'Theil-Sen: {s_rms:.4f} mV/s')
    axes[0].set_title("Root Mean Square (RMS)")
    axes[0].set_ylabel("RMS [mV]")
    axes[0].legend(loc="upper right")
    axes[0].grid(True, linestyle="--", alpha=0.4)

    mav = df_fatigue["MAV"].values
    s_mav, line_mav = fit_robust_trend(t, mav)
    axes[1].plot(t, mav, color='g', marker='o', markersize=3, linewidth=1.2, label='MAV')
    axes[1].plot(t, line_mav, color='red', linestyle='--',label=f'Theil-Sen: {s_mav:.4f} mV/s')
    axes[1].set_title("Mean Absolute Value (MAV)")
    axes[1].set_ylabel("MAV [mV]")
    axes[1].set_xlabel("time [s]")
    axes[1].legend(loc="upper right")
    axes[1].grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    return fig

def plot_fatigue_jasa(df_fatigue):
    """Plot overall and staged JASA fatigue classification."""
    fig, ax = plt.subplots(figsize=(8, 6))
    jasa = compute_jasa_data(df_fatigue, n_stages=4)

    if jasa is None:
        return fig

    scale = 1000.0
    unit_x = "µV/s"

    all_rms_slopes = [jasa["rms_slope"]] + [s["rms_slope"] for s in jasa["stages"]]
    xs = [s * scale for s in all_rms_slopes]
    ys = [jasa["mdf_slope"]] + [s["mdf_slope"] for s in jasa["stages"]]
    max_x = max(max(abs(x) for x in xs) * 1.35, 1.0)
    max_y = max(max(abs(y) for y in ys) * 1.35, 0.2)

    ax.set_xlim(-max_x, max_x)
    ax.set_ylim(-max_y, max_y)

    ax.axvspan(0, max_x, ymin=0.5, ymax=1.0, color='#add8e6', alpha=0.25, zorder=0)
    ax.axvspan(-max_x, 0, ymin=0.5, ymax=1.0, color='#90ee90', alpha=0.25, zorder=0)
    ax.axvspan(-max_x, 0, ymin=0.0, ymax=0.5, color='#d3d3d3', alpha=0.25, zorder=0)
    ax.axvspan(0, max_x, ymin=0.0, ymax=0.5, color='#ffcc99', alpha=0.30, zorder=0)

    ax.axhline(0, color='black', linewidth=1.1, zorder=1)
    ax.axvline(0, color='black', linewidth=1.1, zorder=1)
    ax.grid(True, linestyle="--", alpha=0.4, zorder=1)

    ax.text(max_x * 0.94, max_y * 0.90, "Force Increase\n(+RMS, +MDF)", ha='right', va='top', fontsize=9, color='black')
    ax.text(-max_x * 0.94, max_y * 0.90, "Recovery\n(-RMS, +MDF)", ha='left', va='top', fontsize=9, color='black')
    ax.text(-max_x * 0.94, -max_y * 0.90, "Force Decrease\n(-RMS, -MDF)", ha='left', va='bottom', fontsize=9, color='black')
    ax.text(max_x * 0.94, -max_y * 0.90, "MUSCLE FATIGUE\n(+RMS, -MDF)", ha='right', va='bottom', fontsize=9, color='black')

    if jasa["stages"]:
        sx = [s["rms_slope"] * scale for s in jasa["stages"]]
        sy = [s["mdf_slope"] for s in jasa["stages"]]
        ax.plot(sx, sy, color='#2980b9', linestyle='--', marker='o', markersize=7, linewidth=1.5, label='Stages (1→4)', zorder=3)
        for s in jasa["stages"]:
            ax.annotate(s["label"], (s["rms_slope"] * scale, s["mdf_slope"]),
                        textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8, color='#1f618d')

    gx = jasa["rms_slope"] * scale
    gy = jasa["mdf_slope"]
    ax.scatter([gx], [gy], color='#e74c3c', edgecolor='black', s=110, marker='X', zorder=5,
               label=f"Overall ({jasa['quadrant']})")
    ax.annotate("Overall", (gx, gy), textcoords="offset points", xytext=(0, -14),
                ha='center', fontsize=8.5, fontweight='bold', color='#c0392b')

    ax.set_title("Joint Analysis of Spectrum and Amplitude (JASA)")
    ax.set_xlabel(f"Amplitude Trend: RMS Slope [{unit_x}]")
    ax.set_ylabel("Spectral Trend: MDF Slope [Hz/s]")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)

    plt.tight_layout()
    return fig