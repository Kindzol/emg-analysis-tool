"""Fatigue-analysis view with spectral, amplitude, and JASA trends."""

import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog,
    QLabel, QScrollArea, QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox, QTextEdit
)

from config import FATIGUE_AMPLITUDE_STATISTICS, FATIGUE_SPECTRAL_STATISTICS, FATIGUE_JASA_STATISTICS
from pattern_parser import pattern_parser
from plots.interactive import plot_fatigue_amplitude_interactive, plot_fatigue_jasa_interactive
from plots.static import plot_fatigue_amplitude, plot_fatigue_jasa
from processing import compute_sliding_window_fatigue, load_csv, trim_edges, fit_robust_trend
from plots import plot_fatigue_spectral_interactive, plot_fatigue_spectral


class FatigueView(QWidget):
    """Provide windowed fatigue analysis for a single EMG recording."""

    def __init__(self, main_window):
        """Initialize fatigue state and build the user interface."""
        super().__init__()
        self.main_window = main_window

        self.current_filepath = None
        self.parsed_info = None
        self.emg_df = None
        self.fatigue_data = None

        self.nav_buttons = {}
        self.current_view = "spectral_trends"
        self.current_fatigue_fig = None

        self._init_ui()

    def _init_ui(self):
        """Build file, windowing, statistics, plot, and log controls."""
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(12)

        left = QVBoxLayout()
        left.setSpacing(10)

        back_btn = QPushButton("← Back to start")
        back_btn.setObjectName("BackButton")
        back_btn.clicked.connect(lambda: self.main_window.switch_to_view("start_view"))
        left.addWidget(back_btn)

        file_group = QGroupBox("File")
        file_group.setMinimumWidth(300)
        fg = QVBoxLayout(file_group)

        self.load_btn = QPushButton("Load CSV...")
        self.load_btn.clicked.connect(self._load_file)
        self.file_label = QLabel("no file loaded")
        self.file_label.setWordWrap(True)

        fg.addWidget(self.load_btn)
        fg.addWidget(self.file_label)
        left.addWidget(file_group)

        # Group: Views
        views_group = QGroupBox("Views")
        vg = QVBoxLayout(views_group)

        views = [
            ("spectral_trends", "Spectral trends (MNF / MDF)"),
            ("amplitude_trends", "Amplitude trends (RMS / MAV)"),
            ("jasa_diagram", "JASA diagram (2D fatigue)"),
        ]

        for key, text in views:
            btn = QPushButton(text)
            btn.setEnabled(False)
            btn.clicked.connect(lambda checked, k=key: self._switch_view(k))
            vg.addWidget(btn)
            self.nav_buttons[key] = btn

        left.addWidget(views_group)

        win_group = QGroupBox("Windowing Parameters")
        win_layout = QFormLayout(win_group)

        self.win_size_spin = QDoubleSpinBox()
        self.win_size_spin.setRange(0.2, 5.0)
        self.win_size_spin.setSingleStep(0.1)
        self.win_size_spin.setValue(1.0)
        self.win_size_spin.setSuffix(" s")
        self.win_size_spin.valueChanged.connect(self._reprocess_fatigue)
        win_layout.addRow("Window length:", self.win_size_spin)

        self.overlap_spin = QSpinBox()
        self.overlap_spin.setRange(0, 90)
        self.overlap_spin.setSingleStep(5)
        self.overlap_spin.setValue(50)
        self.overlap_spin.setSuffix(" %")
        self.overlap_spin.valueChanged.connect(self._reprocess_fatigue)
        win_layout.addRow("Overlap:", self.overlap_spin)

        self.reset_win_btn = QPushButton("Reset to defaults")
        self.reset_win_btn.clicked.connect(self._reset_windowing_defaults)
        win_layout.addRow(self.reset_win_btn)

        left.addWidget(win_group)

        self.stats_group = QGroupBox("Fatigue metrics and regression")
        self.stats_layout = QVBoxLayout(self.stats_group)
        self.stats_layout.addWidget(QLabel("Load a file to see fatigue metrics"))
        left.addWidget(self.stats_group)

        left.addStretch()
        root_layout.addLayout(left, stretch=0)

        right = QVBoxLayout()
        right.setSpacing(10)

        plot_toolbar = QHBoxLayout()
        plot_toolbar.addStretch()

        self.save_btn = QPushButton("Save plot...")
        self.save_btn.setEnabled(False)
        self.save_btn.clicked.connect(self._save_plot)
        plot_toolbar.addWidget(self.save_btn)

        right.addLayout(plot_toolbar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.plot_container = QWidget()
        self.plot_inner = QVBoxLayout(self.plot_container)
        self.scroll.setWidget(self.plot_container)

        right.addWidget(self.scroll, stretch=1)

        log_group = QGroupBox("Log")
        lg = QVBoxLayout(log_group)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(80)
        lg.addWidget(self.log)
        right.addWidget(log_group)

        root_layout.addLayout(right, stretch=1)

    def _log(self, text):
        """Append a message to the fatigue activity log."""
        self.log.append(text)
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())

    def _reset_windowing_defaults(self):
        """Restore the default window length and overlap."""
        self.win_size_spin.blockSignals(True)
        self.overlap_spin.blockSignals(True)

        self.win_size_spin.setValue(1.0)
        self.overlap_spin.setValue(50)

        self.win_size_spin.blockSignals(False)
        self.overlap_spin.blockSignals(False)

        self._reprocess_fatigue()

    def _reset_data(self):
        """Clear loaded recording, fatigue results, plots, and metrics."""
        self.current_filepath = None
        self.parsed_info = None
        self.emg_df = None
        self.fatigue_data = None
        self.current_fatigue_fig = None

        self.file_label.setText("no file loaded")

        for btn in self.nav_buttons.values():
            btn.setEnabled(False)
        self.save_btn.setEnabled(False)

        while self.plot_inner.count():
            item = self.plot_inner.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        while self.stats_layout.count():
            item = self.stats_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.stats_layout.addWidget(QLabel("Load a file to see fatigue metrics"))

    def _load_file(self):
        """Open a CSV file and run the fatigue processing pipeline."""
        path, _ = QFileDialog.getOpenFileName(self, "Open CSV for Fatigue Analysis", "", "CSV files (*.csv)")
        if not path:
            return

        self._reset_data()

        try:
            self.current_filepath = path
            filename = os.path.basename(path)
            info = pattern_parser(path)
            self.parsed_info = info

            self.file_label.setText(
                f"Patient: {info['participant']}\n"
                f"Exercise: {info['exercise']}\n"
                f"Limb: {info['limb']}"
            )

            self.emg_df, _ = load_csv(path)
            self._log(f"Loaded file: {filename}")

            for btn in self.nav_buttons.values():
                btn.setEnabled(True)
            self.save_btn.setEnabled(True)

            self._reset_windowing_defaults()

        except Exception as e:
            self._log(f"Error loading fatigue file: {e}")
            print(f"Error loading fatigue file: {e}")
            self._reset_data()

    def _reprocess_fatigue(self):
        """Recompute fatigue windows and refresh the active view."""
        if self.emg_df is None or self.emg_df.empty:
            return

        win_sec = self.win_size_spin.value()
        overlap_pct = self.overlap_spin.value() / 100.0

        try:
            full_data = compute_sliding_window_fatigue(
                self.emg_df,
                window_sec=win_sec,
                overlap=overlap_pct
            )
            self.fatigue_data = trim_edges(full_data, start_sec=3.0, end_sec=3.0)
            self._log(f"Windows after trim: {len(self.fatigue_data)}/{len(full_data)}")
            self._log(f"Reprocessed fatigue (Window: {win_sec}s, Overlap: {int(overlap_pct*100)}%)")

            self._switch_view(self.current_view)
            self._update_stats()

        except Exception as e:
            self._log(f"Error reprocessing fatigue data: {e}")
            print(f"Error reprocessing fatigue data: {e}")

    def _switch_view(self, view):
        """Display the requested spectral, amplitude, or JASA fatigue view."""
        self.current_view = view

        while self.plot_inner.count():
            item = self.plot_inner.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if self.fatigue_data is None or self.fatigue_data.empty:
            return

        if view == "spectral_trends":
            chart_widget = plot_fatigue_spectral_interactive(self.fatigue_data)
            chart_widget.setMinimumHeight(550)
            self.plot_inner.addWidget(chart_widget)

            self.current_fatigue_fig = plot_fatigue_spectral(self.fatigue_data)

        elif view == "amplitude_trends":
            chart_widget = plot_fatigue_amplitude_interactive(self.fatigue_data)
            chart_widget.setMinimumHeight(550)
            self.plot_inner.addWidget(chart_widget)
            self.current_fatigue_fig = plot_fatigue_amplitude(self.fatigue_data)

        elif view == "jasa_diagram":
            chart_widget = plot_fatigue_jasa_interactive(self.fatigue_data)
            chart_widget.setMinimumHeight(550)
            self.plot_inner.addWidget(chart_widget)
            self.current_fatigue_fig = plot_fatigue_jasa(self.fatigue_data)
        self._update_stats()

    def _update_stats(self):
        """Populate fatigue metric labels for the active analysis type."""
        while self.stats_layout.count():
            item = self.stats_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if self.fatigue_data is None or self.fatigue_data.empty:
            self.stats_layout.addWidget(QLabel("Load a file to see fatigue metrics"))
            return

        if self.current_view == "amplitude_trends":
            stats_list = FATIGUE_AMPLITUDE_STATISTICS
        elif self.current_view == "jasa_diagram":
            stats_list = FATIGUE_JASA_STATISTICS
        else:
            stats_list = FATIGUE_SPECTRAL_STATISTICS

        for label_text, calc_fn in stats_list:
            val_str = calc_fn(self.fatigue_data, fit_robust_trend)
            self.stats_layout.addWidget(QLabel(f"<b>{label_text}:</b> {val_str}"))

    def _save_plot(self):
        """Save the current fatigue plot to disk."""
        if not hasattr(self, 'current_fatigue_fig') or self.current_fatigue_fig is None:
            self._log("No active plot to save.")
            return

        if getattr(self, 'parsed_info', None):
            try:
                info = self.parsed_info
                participant = info['participant']
                limb_str = f"{info['limb'].replace(' ', '_')}_limb" if "limb" not in info['limb'] else info['limb'].replace(' ', '_')
                signal_type = info['signal_type']

                ex = info.get('exercise_key', info['exercise'])
                if info.get('exercise_variant') is not None:
                    ex = f"{ex}{info['exercise_variant']}"

                view_key = getattr(self, 'current_view', 'fatigue')

                default_name = (
                    f"{participant}_"
                    f"{limb_str}_"
                    f"{signal_type}_"
                    f"{ex}_"
                    f"{view_key}"
                )
            except Exception:
                default_name = f"fatigue_{getattr(self, 'current_view', 'plot')}"
        else:
            default_name = f"fatigue_{getattr(self, 'current_view', 'plot')}"

        path, _ = QFileDialog.getSaveFileName(
            self, "Save Fatigue Plot", default_name, "PNG (*.png);;PDF (*.pdf);;SVG (*.svg);;EPS (*.eps)"
        )
        if not path:
            return

        try:
            self.current_fatigue_fig.savefig(path, dpi=150, bbox_inches="tight")
            self._log(f"Saved plot to: {os.path.basename(path)}")
        except Exception as e:
            self._log(f"Error saving fatigue plot: {e}")
            print(f"Error saving fatigue plot: {e}")