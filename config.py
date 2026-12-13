"""Shared configuration values and presentation helpers for EMG analysis."""

FS = 1000
K = 0.45
SQUAT_K = 0.75
WINDOW_MS = 200
TRIM_PERCENT = 0.1 # trim 10% from the start and end of each contraction

def default_k_for_exercise(exercise_key):
    """Return the onset-detection threshold factor for an exercise."""
    if exercise_key in {"przysiadyprzed", "przysiadypo"}:
        return SQUAT_K
    return K


def _amp_str(val_mv, decimals_mv=3, decimals_uv=1):
    """Format an amplitude as microvolts or millivolts."""
    if abs(val_mv) < 1.0:
        return f"{val_mv * 1000.0:.{decimals_uv}f} µV"
    return f"{val_mv:.{decimals_mv}f} mV"


STATISTICS = {
    "raw": [
        ("samples", lambda e, f: f"{len(e):,}"),
        ("duration", lambda e, f: f"{len(e)/FS:.1f} s"),
        ("max amplitude", lambda e, f: _amp_str(e['emg value'].abs().max())),
        ("max filtered", lambda e, f: _amp_str(e['emg filtered'].abs().max())),
    ],
    "rectified": [
        ("samples", lambda e, f: f"{len(e):,}"),
        ("duration", lambda e, f: f"{len(e)/FS:.1f} s"),
        ("max rectified", lambda e, f: _amp_str(e['emg rectified'].abs().max())),
    ],
    "onset": [
        ("contractions", lambda e, f: str(len(f))),
        ("threshold", lambda e, f: _amp_str(e['threshold'].iloc[0])),
        ("avg duration", lambda e, f: f"{f['duration samples'].mean():.0f} samples" if len(f) else "—"),
    ],
    "time features": [
        ("contractions", lambda e, f: str(len(f))),
        ("avg RMS", lambda e, f: _amp_str(f['RMS'].mean()) if len(f) else "—"),
        ("avg MAV", lambda e, f: _amp_str(f['MAV'].mean()) if len(f) else "—"),
        ("avg ZCR", lambda e, f: f"{f['ZCR'].mean():.4f}" if len(f) else "—"),
        ("avg WL", lambda e, f: _amp_str(f['WL'].mean()) if len(f) else "—"),
    ],
    "frequency features": [
        ("contractions", lambda e, f: str(len(f))),
        ("avg MNF", lambda e, f: f"{f['MNF'].mean():.1f} Hz" if len(f) else "—"),
        ("avg MDF", lambda e, f: f"{f['MDF'].mean():.1f} Hz" if len(f) else "—"),
    ],
}

def _comp_amp_pair(val_a, val_b):
    """Format a pair of compared amplitudes in a stable display unit."""
    if abs(val_a) < 1.0 and abs(val_b) < 1.0:
        return f"{val_a * 1000.0:.1f} / {val_b * 1000.0:.1f} µV"
    return f"{val_a:.3f} / {val_b:.3f} mV"


COMPARE_STATISTICS = {
    "compare_onset": [
        ("Contractions A / B",
         lambda emg_a, emg_b, fa, fb, pa, pb: f"{len(fa)} / {len(fb)}" if fa is not None and fb is not None else "—"),
    ],
    "overlay_ensemble": [
        ("Profile Peak RMS A / B",
         lambda emg_a, emg_b, fa, fb, pa, pb: _comp_amp_pair(pa['mean'].max(), pb['mean'].max()) if pa and pb else "—"),
        ("Profile Mean Env A / B",
         lambda emg_a, emg_b, fa, fb, pa, pb: _comp_amp_pair(pa['mean'].mean(), pb['mean'].mean()) if pa and pb else "—"),
        ("Profile Peak Progress",
         lambda emg_a, emg_b, fa, fb, pa, pb: f"{pa['x_common'][pa['mean'].argmax()]:.0f}% / {pb['x_common'][pb['mean'].argmax()]:.0f}%" if pa and pb else "—"),
        ("Profile Peak Change",
         lambda emg_a, emg_b, fa, fb, pa, pb: f"{((pb['mean'].max() - pa['mean'].max()) / pa['mean'].max() * 100):+.1f}%" if pa and pb else "—"),
    ],
}

def _trend_str(df, fit, col, auto_si=False):
    """Format a fitted trend slope for a feature table."""
    if len(df) < 3:
        return "—"
    slope, _ = fit(df["time"].values, df[col].values)

    if auto_si:
        if df[col].abs().max() < 1.0:
            return f"{slope * 1000.0:.2f} µV/s"
        return f"{slope:.4f} mV/s"

    return f"{slope:.3f} Hz/s"


def _delta_str(df, fit, col):
    """Format the percentage change predicted by a fitted trend."""
    if len(df) < 6:
        return "—"
    _, line = fit(df["time"].values, df[col].values)
    return f"{(line[-1] - line[0]) / line[0] * 100:+.1f}%" if line[0] > 0 else "—"


FATIGUE_SPECTRAL_STATISTICS = [
    ("MNF Slope", lambda df, fit: _trend_str(df, fit, "MNF")),
    ("MNF Δ (trend)", lambda df, fit: _delta_str(df, fit, "MNF")),
    ("MDF Slope", lambda df, fit: _trend_str(df, fit, "MDF")),
    ("MDF Δ (trend)", lambda df, fit: _delta_str(df, fit, "MDF")),
]

FATIGUE_AMPLITUDE_STATISTICS = [
    ("RMS Slope", lambda df, fit: _trend_str(df, fit, "RMS", auto_si=True)),
    ("RMS Δ (trend)", lambda df, fit: _delta_str(df, fit, "RMS")),
    ("MAV Slope", lambda df, fit: _trend_str(df, fit, "MAV", auto_si=True)),
    ("MAV Δ (trend)", lambda df, fit: _delta_str(df, fit, "MAV")),
]

def _jasa_state_str(df, fit):
    """Classify the JASA quadrant represented by a fatigue dataframe."""
    if len(df) < 3:
        return "—"
    rms_s, _ = fit(df["time"].values, df["RMS"].values)
    mdf_s, _ = fit(df["time"].values, df["MDF"].values)
    if rms_s >= 0 and mdf_s < 0:
        return "Muscle Fatigue"
    elif rms_s >= 0 and mdf_s >= 0:
        return "Force Increase"
    elif rms_s < 0 and mdf_s >= 0:
        return "Recovery"
    return "Force Decrease"


FATIGUE_JASA_STATISTICS = [
    ("Dominant state", lambda df, fit: _jasa_state_str(df, fit)),
    ("RMS Slope", lambda df, fit: _trend_str(df, fit, "RMS", auto_si=True)),
    ("MDF Slope", lambda df, fit: _trend_str(df, fit, "MDF")),
]

VIEW_NAMES = {
    "raw": "raw_vs_filtered",
    "rectified": "rectified",
    "onset": "onset_detection",
    "time features": "time_domain",
    "frequency features": "frequency_domain",
}