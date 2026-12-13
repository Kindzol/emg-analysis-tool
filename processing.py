"""This module contains the core signal processing functions for the EMG analysis tool."""

import numpy as np
import pandas as pd
from scipy.signal import butter, filtfilt, iirnotch
from scipy.stats import theilslopes
from config import FS, K, WINDOW_MS, TRIM_PERCENT


def load_csv(filepath):
    """Load a CSV and return the two relevant EMG columns.

    Args:
        filepath: Path to an EMG CSV file.

    Returns:
        A tuple containing the cleaned dataframe and number of removed rows.
    """
    df = pd.read_csv(filepath)

    # extracting only emg columns: "emg smp0" and "emg val0", because next chanel was always equal to 0
    emg = df[["emg smp0", "emg val0"]].copy()
    emg.columns = ["sample", "emg value"] #changed names for better understanding

    # removing rows where the signal is equal to 0
    before = len(emg)
    emg = emg[emg["sample"].diff().fillna(1) > 0]
    emg = emg.reset_index(drop=True)
    after = len(emg)
    removed = before - after

    return emg, removed




# bandpass + notch filter
# bandpass 20–450 Hz keeps only the real EMG signal
# notch at 50 Hz removes electrical noise from the power grid

# FS = 1000 from config file


def bandpass_filter(signal, lowcut=20, highcut=450, fs=FS, order=4):
    """Apply a zero-phase Butterworth bandpass filter."""
    b, a = butter(order, [lowcut, highcut], btype="band", fs=fs)
    return filtfilt(b, a, signal) # no shift in filtfilt


def notch_filter(signal, freq=50, fs=FS, quality=30):
    """Apply a zero-phase notch filter to remove line noise."""
    b, a = iirnotch(freq, quality, fs)
    return filtfilt(b, a, signal)


def apply_filters(emg):
    """Bandpass and notch-filter EMG data, then add rectified values."""
    raw = emg["emg value"].values
    filtered = bandpass_filter(raw)
    filtered = notch_filter(filtered)
    emg["emg filtered"] = filtered

    # rectification
    emg["emg rectified"] = np.abs(filtered)
    return emg


def merge_close_events(active_mask, min_gap_ms=100, fs=FS):
    """Close short inactive gaps in a binary activity mask."""
    if min_gap_ms <= 0:
        return active_mask

    min_gap_samples = int(min_gap_ms * fs / 1000)
    diff = np.diff(np.pad(active_mask.astype(int), (1, 1), 'constant'))
    starts = np.where(diff == 1)[0]
    ends = np.where(diff == -1)[0]

    merged_mask = active_mask.copy()

    for i in range(len(starts) - 1):
        gap = starts[i + 1] - ends[i]
        if gap < min_gap_samples:
            merged_mask[ends[i]:starts[i + 1]] = 1

    return merged_mask


# onset detection - rms-based
def onset_detection(emg, k=K, min_gap_ms=100):
    """Detect contractions from an RMS envelope and threshold."""
    window = int(WINDOW_MS * FS / 1000)# number of samples in the window

    rms = (emg["emg rectified"].pow(2) .rolling(window=window, center=True).mean().apply(np.sqrt))
    emg["emg rms"] = rms

    threshold = rms.dropna().mean() * k
    emg["threshold"] = threshold

    raw_active = (rms > threshold).astype(int).values
    merged_active = merge_close_events(raw_active, min_gap_ms=min_gap_ms, fs=FS)
    emg["active"] = merged_active
    return emg


def get_contractions(emg, min_duration=150, trim_percent=TRIM_PERCENT):
    """Extract active signal segments and mark their trimmed regions."""
    # trim 10% from the start and end of each contraction
    contractions = []
    active = emg["active"].values
    in_contraction = False
    start = 0

    for i in range(len(active)):
        if active[i] == 1 and not in_contraction:
            start = i
            in_contraction = True
        elif active[i] == 0 and in_contraction:
            in_contraction = False
            duration = i - start
            if duration >= min_duration:
                trim = int(duration * trim_percent)
                contractions.append(emg.iloc[start + trim: i - trim].copy())

    if in_contraction:
        duration = len(active) - start
        if duration >= min_duration:
            trim = int(duration * trim_percent)
            contractions.append(emg.iloc[start + trim: len(active) - trim].copy())

    emg["active trimmed"] = 0
    for contraction in contractions:
        emg.loc[contraction.index, "active trimmed"] = 1

    return emg, contractions


def time_domain_features(contraction_df):
    """Calculate RMS, MAV, ZCR, WL, and duration features."""
    signal = contraction_df["emg filtered"].values
    length = len(signal)

    rms = np.sqrt(np.mean(signal ** 2))
    mav = np.mean(np.abs(signal))
    zcr = np.sum(np.diff(np.sign(signal)) != 0) / length
    wl = np.sum(np.abs(np.diff(signal)))

    return {
        "RMS": rms,
        "MAV": mav,
        "ZCR": zcr,
        "WL": wl,
        "duration samples": length
    }

def frequency_domain_features(contraction_df, fs=FS):
    """Calculate mean and median frequency features with a Fourier spectrum."""
    signal = contraction_df["emg filtered"].values

    # fourier my love
    N = len(signal)

    T = 1 / fs # time step

    fft_values = np.fft.rfft(signal) # rfft because the signal is real-valued, we only need the positive frequencies

    freq = np.fft.rfftfreq(N, T) # frequency axis in Hz

    amplitude = np.abs(fft_values) # amplitude at each frequency
    power = amplitude ** 2 # power spectrum

    # parameters
    # MNF
    mnf = np.sum(freq * power) / np.sum(power)

    # MDF
    cumulative_power = np.cumsum(power)
    total_power = cumulative_power[-1] # total power of the signal
    mdf = freq[np.where(cumulative_power >= total_power / 2)[0][0]] # so the first moment when the cumulative power exceeded half

    return {
        "MNF": mnf,
        "MDF": mdf
    }


def process_file(filepath, k=K, min_duration=150, min_gap_ms=100):
    """Run the complete processing pipeline for one EMG file."""
    emg, removed = load_csv(filepath)

    emg = apply_filters(emg)
    emg = onset_detection(emg, k=k, min_gap_ms=min_gap_ms)
    emg, contractions = get_contractions(emg, min_duration=min_duration)

    features_list = []
    for i, contraction in enumerate(contractions):
        features = time_domain_features(contraction)
        features.update(frequency_domain_features(contraction))
        features["contraction id"] = i + 1
        features_list.append(features)

    features_df = pd.DataFrame(features_list)
    return emg, contractions, features_df, removed


def ensemble_averaging(contractions, num_points=100):
    """Normalize and average contraction envelopes onto a common scale."""
    if not contractions:
        return None

    x_common = np.linspace(0, 100, num_points) # common scale from 0 to 100% of the contraction
    all_signals = []

    for contraction in contractions:
        if "emg rms" not in contraction.columns or contraction["emg rms"].empty:
            continue

        y = contraction["emg rms"].values
        x_orig = np.linspace(0, 100, len(y))

        # interpolate the signal so every contraction has the same number of points
        y_norm = np.interp(x_common, x_orig, y)
        all_signals.append(y_norm)

    if not all_signals:
        return None

    all_signals = np.array(all_signals)

    # mean and std at each point of the contraction
    mean_signal = np.mean(all_signals, axis=0)
    std_signal = np.std(all_signals, axis=0)

    return {
        "x_common": x_common,
        "mean": mean_signal,
        "std": std_signal,
        "all_signals": all_signals
    }


# computing the features in sliding windows over the entire signal, instead of per contraction
# we can see how features change over time, and thus assess fatigue
# so we move a window of a given size (in seconds) over the entire signal, with a given step

def compute_sliding_window_fatigue(emg_df, window_sec=1.0, overlap=0.5, fs=FS):
    """Compute time- and frequency-domain features in sliding windows."""
    if "emg filtered" in emg_df.columns:
        signal_df = emg_df
    else:
        emg_df = apply_filters(emg_df)
        signal_df = emg_df

    win_samples = int(window_sec * fs)
    step_samples = int(win_samples * (1 - overlap))

    if step_samples < 1:
        step_samples = 1

    total_samples = len(signal_df)
    results = []

    for start in range(0, total_samples - win_samples + 1, step_samples):
        window_df = signal_df.iloc[start: start + win_samples]
        t_mid = (start + win_samples / 2.0) / fs
        feats = time_domain_features(window_df)
        feats.update(frequency_domain_features(window_df, fs=fs))
        feats["time"] = t_mid

        results.append(feats)

    df = pd.DataFrame(results)
    if df.empty:
        return df
    return df


def trim_edges(df, start_sec=3.0, end_sec=3.0):
    """Remove time intervals from both ends of fatigue feature data."""
    if df.empty:
        return df

    t0 = df["time"].iloc[0] + start_sec
    t1 = df["time"].iloc[-1] - end_sec
    trimmed = df[(df["time"] >= t0) & (df["time"] <= t1)]

    # if trimming would leave too little data we keep the original
    if len(trimmed) < 10:
        return df

    return trimmed.reset_index(drop=True)


def fit_robust_trend(x, y):
    """Fit a Theil-Sen trend and return its slope and fitted line."""
    if len(x) < 3:
        return 0.0, y

    slope, intercept, _, _ = theilslopes(y, x)
    line_y = slope * x + intercept
    return slope, line_y

def classify_jasa_quadrant(rms_slope, mdf_slope):
    """Classify RMS and MDF slope signs into a JASA quadrant."""
    if rms_slope >= 0 and mdf_slope < 0:
        return "Muscle Fatigue"
    elif rms_slope >= 0 and mdf_slope >= 0:
        return "Force Increase"
    elif rms_slope < 0 and mdf_slope >= 0:
        return "Recovery"
    else:
        return "Force Decrease"


def compute_jasa_data(df_fatigue, n_stages=4):
    """Compute overall and staged JASA fatigue classification data."""
    if df_fatigue is None or len(df_fatigue) < 3:
        return None

    t = df_fatigue["time"].values
    rms_slope, _ = fit_robust_trend(t, df_fatigue["RMS"].values)
    mdf_slope, _ = fit_robust_trend(t, df_fatigue["MDF"].values)

    stages = []
    index_chunks = np.array_split(np.arange(len(df_fatigue)), n_stages)
    for idx, idx_chunk in enumerate(index_chunks):
        if len(idx_chunk) < 3:
            continue
        chunk = df_fatigue.iloc[idx_chunk]
        ct = chunk["time"].values
        s_rms, _ = fit_robust_trend(ct, chunk["RMS"].values)
        s_mdf, _ = fit_robust_trend(ct, chunk["MDF"].values)
        stages.append({
            "stage": idx + 1,
            "rms_slope": s_rms,
            "mdf_slope": s_mdf,
            "label": f"Stage {idx + 1}"
        })

    return {
        "rms_slope": rms_slope,
        "mdf_slope": mdf_slope,
        "quadrant": classify_jasa_quadrant(rms_slope, mdf_slope),
        "stages": stages,
    }