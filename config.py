FS = 1000 # I NEED TO CHECK THIS VALUE, BECAUSE IT IS NOT MENTIONED IN THE DATASET
K = 0.75
WINDOW_MS = 200
TRIM_PERCENT = 0.1 # trim 10% from the start and end of each contraction

STATISTICS = {
    "raw": [
        ("samples", lambda e, f: f"{len(e):,}"),
        ("duration", lambda e, f: f"{len(e)/1000:.1f} s"),
        ("max amplitude", lambda e, f: f"{e['emg value'].abs().max():.3f} mV"),
        ("max filtered", lambda e, f: f"{e['emg filtered'].abs().max():.3f} mV")
    ],
    "rectified": [
        ("samples", lambda e, f: f"{len(e):,}"),
        ("duration", lambda e, f: f"{len(e)/1000:.1f} s"),
        ("max rectified", lambda e, f: f"{e['emg rectified'].abs().max():.3f} mV"),
    ],
    "onset": [
        ("contractions", lambda e, f: str(len(f))),
        ("threshold", lambda e, f: f"{e['threshold'].iloc[0]:.4f} mV"),
        ("avg duration", lambda e, f: f"{f['duration samples'].mean():.0f} samples" if len(f) else "—"),
    ],
    "time features": [
        ("contractions", lambda e, f: str(len(f))),
        ("avg RMS", lambda e, f: f"{f['RMS'].mean():.4f} mV" if len(f) else "—"),
        ("avg MAV", lambda e, f: f"{f['MAV'].mean():.4f} mV" if len(f) else "—"),
        ("avg ZCR", lambda e, f: f"{f['ZCR'].mean():.4f}" if len(f) else "—"),
        ("avg WL", lambda e, f: f"{f['WL'].mean():.4f} mV" if len(f) else "—"),
    ],
    "frequency features": [
        ("contractions", lambda e, f: str(len(f))),
        ("avg MNF", lambda e, f: f"{f['MNF'].mean():.1f} Hz" if len(f) else "—"),
        ("avg MDF", lambda e, f: f"{f['MDF'].mean():.1f} Hz" if len(f) else "—"),
    ],
}

COMPARE_STATISTICS = [
    ("Contractions A / B",
     lambda prof_a, prof_b: f"{len(prof_a['all_signals'])} / {len(prof_b['all_signals'])}" if prof_a and prof_b else "—"),

    ("Profile Peak RMS A / B",
     lambda prof_a, prof_b: f"{prof_a['mean'].max() * 1000:.1f} / {prof_b['mean'].max() * 1000:.1f} µV" if prof_a and prof_b else "—"),

    ("Profile Mean Env A / B",
     lambda prof_a, prof_b: f"{prof_a['mean'].mean() * 1000:.1f} / {prof_b['mean'].mean() * 1000:.1f} µV" if prof_a and prof_b else "—"),

    ("Profile Peak Progress",
     lambda prof_a, prof_b: f"{prof_a['x_common'][prof_a['mean'].argmax()]:.0f}% / {prof_b['x_common'][prof_b['mean'].argmax()]:.0f}%" if prof_a and prof_b else "—"),

    ("Profile Peak Change",
     lambda prof_a, prof_b: f"{((prof_b['mean'].max() - prof_a['mean'].max()) / prof_a['mean'].max() * 100):+.1f}%" if prof_a and prof_b else "—"),
]

FATIGUE_STATISTICS = [
    ("MNF Slope", lambda df, fit: f"{fit(df['time'].values, df['MNF'].values)[0]:.3f} Hz/s (R²={fit(df['time'].values, df['MNF'].values)[1]:.2f})" if len(df) else "—"),
    ("MNF Δ", lambda df, fit: f"{((df['MNF'].iloc[-1] - df['MNF'].iloc[0]) / df['MNF'].iloc[0] * 100):+.1f}%" if len(df) and df['MNF'].iloc[0] > 0 else "—"),
    ("MDF Slope", lambda df, fit: f"{fit(df['time'].values, df['MDF'].values)[0]:.3f} Hz/s (R²={fit(df['time'].values, df['MDF'].values)[1]:.2f})" if len(df) else "—"),
    ("MDF Δ", lambda df, fit: f"{((df['MDF'].iloc[-1] - df['MDF'].iloc[0]) / df['MDF'].iloc[0] * 100):+.1f}%" if len(df) and df['MDF'].iloc[0] > 0 else "—"),
]

VIEW_NAMES = {
    "raw": "raw_vs_filtered",
    "rectified": "rectified",
    "onset": "onset_detection",
    "time features": "time_domain",
    "frequency features": "frequency_domain",
}