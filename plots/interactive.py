"""PyQtGraph widgets for interactive EMG signal and fatigue plots."""

import numpy as np
import pyqtgraph as pg
from config import FS
from plots.utils import _add_active_regions
from processing import fit_robust_trend, compute_jasa_data


# single file

def plot_raw_vs_filtered_interactive(emg):
    """Create an interactive raw-versus-filtered EMG plot."""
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

def rectified_emg_interactive(emg):
    """Create an interactive filtered-versus-rectified EMG plot."""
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

def plot_onset_detection_interactive(emg):
    """Create an interactive onset-detection and RMS threshold plot."""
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


def plot_time_domain_interactive(emg, features_df):
    """Create interactive plots of detected activity and time-domain features."""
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
            p.getAxis('left').enableAutoSIPrefix(False)
        p.setLabel('bottom', 'contraction id')
        p.plot(cid, values, pen=None, symbol='o', symbolSize=9, symbolBrush=color, symbolPen=pg.mkPen('k', width=0.6))
        p.showGrid(x=True, y=True, alpha=0.4)
        feature_plots.append(p)

    for p in feature_plots[1:]:
        p.setXLink(feature_plots[0])

    win.ci.layout.setRowStretchFactor(0, 5)
    for r in range(1, 5):
        win.ci.layout.setRowStretchFactor(r, 4)
    win.setMinimumHeight(1650)

    return win

def plot_frequency_domain_interactive(emg, features_df):
    """Create interactive plots of detected activity and frequency features."""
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
    p1.plot(cid, features_df["MNF"].values, pen=None, symbol='o', symbolSize=9, symbolBrush='#dc143c', symbolPen=pg.mkPen('k', width=0.6))
    p1.showGrid(x=True, y=True, alpha=0.4)

    p2 = win.addPlot(row=2, col=0, title="MDF per contraction")
    p2.setLabel('left', 'MDF', units='Hz')
    p2.setLabel('bottom', 'contraction id')
    p2.plot(cid, features_df["MDF"].values, pen=None, symbol='o', symbolSize=9, symbolBrush='#008080', symbolPen=pg.mkPen('k', width=0.6))
    p2.showGrid(x=True, y=True, alpha=0.4)

    p2.setXLink(p1)

    win.ci.layout.setRowStretchFactor(0, 1)
    win.ci.layout.setRowStretchFactor(1, 1)
    win.ci.layout.setRowStretchFactor(2, 1)
    win.setMinimumHeight(820)

    return win



# second screen with comparing two files

def plot_compare_signals_and_ensemble_averaging_interactive(emg_a, emg_b, profile_a, profile_b):
    """Create interactive RMS and ensemble-profile plots for two files."""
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


def plot_compare_feature_trend_interactive(features_a, features_b, feature_name="RMS"):
    """Create an interactive contraction trend plot for two files."""
    win = pg.GraphicsLayoutWidget()
    win.setWindowTitle(f"Feature Comparison ({feature_name})")

    amplitude_feature = feature_name in ["RMS", "MAV", "WL"]
    unit_str = "Hz" if feature_name in ["MNF", "MDF"] else ("mV" if amplitude_feature else "")
    value_scale = 1.0

    if amplitude_feature:
        available_values = [
            features[feature_name].to_numpy()
            for features in (features_a, features_b)
            if features is not None and not features.empty and feature_name in features.columns
        ]
        if available_values:
            finite_values = np.concatenate(available_values)
            finite_values = finite_values[np.isfinite(finite_values)]
            if finite_values.size and np.max(np.abs(finite_values)) < 1.0:
                unit_str = "µV"
                value_scale = 1000.0

    p = win.addPlot(title=f"Contraction-by-Contraction Values: {feature_name}")
    p.setLabel('left', feature_name, units=unit_str)
    p.setLabel('bottom', 'contraction id')
    p.getAxis('left').enableAutoSIPrefix(False)
    p.addLegend(offset=(-10, 10))
    p.showGrid(x=True, y=True, alpha=0.3)

    if features_a is not None and not features_a.empty and feature_name in features_a.columns:
        x_a = np.arange(1, len(features_a) + 1)
        y_a = features_a[feature_name].values * value_scale
        pen_a = pg.mkPen(color='b', width=1.5, style=pg.QtCore.Qt.PenStyle.DashLine)
        p.plot(x_a, y_a, pen=pen_a, symbol='o', symbolSize=8, symbolBrush='b',
               symbolPen=pg.mkPen('k', width=0.5), name="File A")

    if features_b is not None and not features_b.empty and feature_name in features_b.columns:
        x_b = np.arange(1, len(features_b) + 1)
        y_b = features_b[feature_name].values * value_scale
        pen_b = pg.mkPen(color='r', width=1.5, style=pg.QtCore.Qt.PenStyle.DashLine)
        p.plot(x_b, y_b, pen=pen_b, symbol='o', symbolSize=8, symbolBrush='r',
               symbolPen=pg.mkPen('k', width=0.5), name="File B")

    return win


def plot_compare_onset_interactive(emg_a, emg_b):
    """Create an interactive comparison of detected onset regions."""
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



def plot_fatigue_spectral_interactive(df_fatigue):
    """Create an interactive MNF/MDF fatigue trend plot."""
    win = pg.GraphicsLayoutWidget()

    t = df_fatigue["time"].values
    mnf = df_fatigue["MNF"].values
    mdf = df_fatigue["MDF"].values

    s_mnf, line_mnf = fit_robust_trend(t, mnf)
    s_mdf, line_mdf = fit_robust_trend(t, mdf)

    p1 = win.addPlot(title=f"Mean Frequency (MNF) | Theil-Sen slope")
    p1.setLabel('left', "MNF", units="Hz")
    p1.showGrid(x=True, y=True, alpha=0.3)
    p1.plot(t, mnf, pen=pg.mkPen('#dc143c', width=1.5), symbol='o', symbolBrush=pg.mkBrush('#dc143c'), symbolSize=4)
    p1.plot(t, line_mnf, pen=pg.mkPen('r', width=2, style=pg.QtCore.Qt.PenStyle.DashLine))

    win.nextRow()

    p2 = win.addPlot(title=f"Median Frequency (MDF) | Theil-Sen slope")
    p2.setLabel('left', "MDF", units="Hz")
    p2.showGrid(x=True, y=True, alpha=0.3)
    p2.plot(t, mdf, pen=pg.mkPen('#008080', width=1.5), symbol='o', symbolBrush=pg.mkBrush('#008080'), symbolSize=4)
    p2.plot(t, line_mdf, pen=pg.mkPen('r', width=2, style=pg.QtCore.Qt.PenStyle.DashLine))

    win.nextRow()
    p2.setXLink(p1)

    return win

def plot_fatigue_amplitude_interactive(df_fatigue):
    """Create an interactive RMS/MAV fatigue trend plot."""
    win = pg.GraphicsLayoutWidget()

    t = df_fatigue["time"].values
    rms_v = df_fatigue["RMS"].values / 1000.0
    mav_v = df_fatigue["MAV"].values / 1000.0

    s_rms, line_rms = fit_robust_trend(t, df_fatigue["RMS"].values)
    s_mav, line_mav = fit_robust_trend(t, df_fatigue["MAV"].values)

    p1 = win.addPlot(title=f"Root Mean Square (RMS) | Theil-Sen slope")
    p1.setLabel('left', "RMS", units="V")
    p1.showGrid(x=True, y=True, alpha=0.3)
    p1.plot(t, rms_v, pen=pg.mkPen('#ff8c00', width=1.5), symbol='o', symbolBrush=pg.mkBrush('#ff8c00'), symbolSize=4)
    p1.plot(t, line_rms / 1000.0, pen=pg.mkPen('r', width=2, style=pg.QtCore.Qt.PenStyle.DashLine))

    win.nextRow()

    p2 = win.addPlot(title=f"Mean Absolute Value (MAV) | Theil-Sen slope")
    p2.setLabel('left', "MAV", units="V")
    p2.setLabel('bottom', "Time", units="s")
    p2.showGrid(x=True, y=True, alpha=0.3)
    p2.plot(t, mav_v, pen=pg.mkPen('g', width=1.5), symbol='o', symbolBrush=pg.mkBrush('g'), symbolSize=4)
    p2.plot(t, line_mav / 1000.0, pen=pg.mkPen('r', width=2, style=pg.QtCore.Qt.PenStyle.DashLine))

    p2.setXLink(p1)

    return win

def plot_fatigue_jasa_interactive(df_fatigue):
    """Create an interactive JASA quadrant and stage plot."""
    win = pg.GraphicsLayoutWidget()
    jasa = compute_jasa_data(df_fatigue, n_stages=4)

    p = win.addPlot(title="Joint Analysis of Spectrum and Amplitude (JASA)")
    p.showGrid(x=True, y=True, alpha=0.3)

    if jasa is None:
        return win

    scale = 1000.0
    unit_x = "µV/s"

    p.setLabel('bottom', f"Amplitude Trend: RMS Slope ({unit_x})")
    p.setLabel('left', "Spectral Trend: MDF Slope (Hz/s)")
    p.getAxis('left').enableAutoSIPrefix(False)

    all_rms_slopes = [jasa["rms_slope"]] + [s["rms_slope"] for s in jasa["stages"]]
    xs = [s * scale for s in all_rms_slopes]
    ys = [jasa["mdf_slope"]] + [s["mdf_slope"] for s in jasa["stages"]]
    max_x = max(max(abs(x) for x in xs) * 1.35, 1.0)
    max_y = max(max(abs(y) for y in ys) * 1.35, 0.2)
    p.setXRange(-max_x, max_x, padding=0)
    p.setYRange(-max_y, max_y, padding=0)

    quadrant_boxes = [
        (0, 0, max_x, max_y, (173, 216, 230, 65)),
        (-max_x, 0, max_x, max_y, (144, 238, 144, 65)),
        (-max_x, -max_y, max_x, max_y, (211, 211, 211, 65)),
        (0, -max_y, max_x, max_y, (255, 204, 153, 75)),
    ]
    for rx, ry, rw, rh, rgba in quadrant_boxes:
        rect = pg.QtWidgets.QGraphicsRectItem(rx, ry, rw, rh)
        rect.setPen(pg.mkPen(None))
        rect.setBrush(pg.mkBrush(*rgba))
        rect.setZValue(-10)
        p.addItem(rect)

    p.addLine(x=0, pen=pg.mkPen('k', width=1.2))
    p.addLine(y=0, pen=pg.mkPen('k', width=1.2))

    quadrants = [
        (max_x * 0.95, max_y * 0.92, "Force Increase\n(+RMS, +MDF)", (1, 0), 'black'),
        (-max_x * 0.95, max_y * 0.92, "Recovery\n(-RMS, +MDF)", (0, 0), 'black'),
        (-max_x * 0.95, -max_y * 0.92, "Force Decrease\n(-RMS, -MDF)", (0, 1), 'black'),
        (max_x * 0.95, -max_y * 0.92, "MUSCLE FATIGUE\n(+RMS, -MDF)", (1, 1), 'black'),
    ]
    for qx, qy, text, anchor, color in quadrants:
        lbl = pg.TextItem(text=text, anchor=anchor, color=color)
        p.addItem(lbl)
        lbl.setPos(qx, qy)

    if jasa["stages"]:
        sx = [s["rms_slope"] * scale for s in jasa["stages"]]
        sy = [s["mdf_slope"] for s in jasa["stages"]]
        p.plot(sx, sy, pen=pg.mkPen('#2980b9', width=2, style=pg.QtCore.Qt.PenStyle.DashLine),
               symbol='o', symbolSize=9, symbolBrush='#3498db')

        for s in jasa["stages"]:
            st_lbl = pg.TextItem(text=s["label"], anchor=(0.5, 1.3), color='#1f618d')
            p.addItem(st_lbl)
            st_lbl.setPos(s["rms_slope"] * scale, s["mdf_slope"])

    gx = jasa["rms_slope"] * scale
    gy = jasa["mdf_slope"]
    p.plot([gx], [gy], pen=None, symbol='x', symbolSize=14,
           symbolBrush='#e74c3c', symbolPen=pg.mkPen('k', width=1.2))

    global_lbl = pg.TextItem(text="Overall", anchor=(0.5, -0.4), color='#c0392b')
    p.addItem(global_lbl)
    global_lbl.setPos(gx, gy)

    return win