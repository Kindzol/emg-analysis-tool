"""Public plotting interface for static and interactive EMG visualizations."""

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

from .interactive import (
    plot_raw_vs_filtered_interactive,
    rectified_emg_interactive,
    plot_onset_detection_interactive,
    plot_time_domain_interactive,
    plot_frequency_domain_interactive,
    plot_compare_onset_interactive,
    plot_compare_signals_and_ensemble_averaging_interactive,
    plot_compare_feature_trend_interactive,
    plot_fatigue_spectral_interactive,
    plot_fatigue_amplitude_interactive,
    plot_fatigue_jasa_interactive
)

from .static import (
    plot_raw_vs_filtered,
    rectified_emg,
    plot_onset_detection,
    plot_time_domain,
    plot_frequency_domain,
    plot_compare_onset,
    plot_compare_signals_and_ensemble_averaging,
    plot_compare_feature_trend,
    plot_fatigue_spectral,
    plot_fatigue_amplitude,
    plot_fatigue_jasa
)