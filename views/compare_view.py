"""Side-by-side EMG comparison and feature-analysis view."""

import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog,
    QLabel, QScrollArea, QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox, QComboBox,
    QCheckBox, QTextEdit
)
from PyQt6.QtCore import Qt

from config import K, SQUAT_K, COMPARE_STATISTICS, default_k_for_exercise
from pattern_parser import pattern_parser
from processing import process_file, ensemble_averaging
from plots import (
    plot_compare_signals_and_ensemble_averaging_interactive,
    plot_compare_feature_trend_interactive, plot_compare_onset_interactive, plot_compare_feature_trend,
    plot_compare_onset, plot_compare_signals_and_ensemble_averaging
)
from tables import create_feature_comparison_table


class CompareView(QWidget):
    """Provide controls and plots for comparing two EMG recordings."""

    def __init__(self, main_window):
        """Initialize comparison state and build the user interface."""
        super().__init__()
        self.main_window = main_window

        self.emg_a = self.emg_b = None
        self.contractions_a = self.contractions_b = None
        self.features_a = self.features_b = None

        self._init_ui()

    def _init_ui(self):
        """Build file selectors, onset controls, plots, and statistics."""
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(12)

        # Left panel
        left = QVBoxLayout()
        left.setSpacing(10)

        back_btn = QPushButton("← Back to start")
        back_btn.setObjectName("BackButton")
        back_btn.clicked.connect(lambda: self.main_window.switch_to_view("start_view"))
        left.addWidget(back_btn)

        # Files selection group
        files_group = QGroupBox("Compare Files")
        files_group.setMinimumWidth(300)
        fg = QVBoxLayout(files_group)

        load_a_btn = QPushButton("Load File A (Blue)...")
        load_a_btn.clicked.connect(lambda: self._load_compare_file("A"))
        self.file_a_label = QLabel("A: no file loaded")
        self.file_a_label.setWordWrap(True)

        load_b_btn = QPushButton("Load File B (Red)...")
        load_b_btn.clicked.connect(lambda: self._load_compare_file("B"))
        self.file_b_label = QLabel("B: no file loaded")
        self.file_b_label.setWordWrap(True)

        fg.addWidget(load_a_btn)
        fg.addWidget(self.file_a_label)
        fg.addWidget(load_b_btn)
        fg.addWidget(self.file_b_label)
        left.addWidget(files_group)

        # Views group
        comp_views_group = QGroupBox("Comparison Views")
        cvg = QVBoxLayout(comp_views_group)
        self.comp_nav_buttons = {}

        views = [
            ("compare_onset", "Onset Detection"),
            ("overlay_ensemble", "Overlay and Profile View"),
            ("feature_comparison", "Feature Comparison")
        ]

        for key, text in views:
            btn = QPushButton(text)
            btn.setEnabled(False)
            btn.clicked.connect(lambda checked, k=key: self._switch_compare_view(k))
            cvg.addWidget(btn)
            self.comp_nav_buttons[key] = btn

        left.addWidget(comp_views_group)

        self.comp_onset_group = QGroupBox("Onset Parameters")
        cop_layout = QVBoxLayout(self.comp_onset_group)

        self.link_onset_cb = QCheckBox("Link parameters for A and B")
        self.link_onset_cb.setChecked(True)
        self.link_onset_cb.toggled.connect(self._on_link_onset_toggled)
        cop_layout.addWidget(self.link_onset_cb)

        self.common_onset_widget = QWidget()
        form_common = QFormLayout(self.common_onset_widget)
        form_common.setContentsMargins(0, 5, 0, 0)

        self.k_spin_common = QDoubleSpinBox()
        self.k_spin_common.setRange(0.1, 2.5)
        self.k_spin_common.setSingleStep(0.05)
        self.k_spin_common.setValue(K)
        self.k_spin_common.valueChanged.connect(self._reprocess_compare_files)
        form_common.addRow("Threshold K:", self.k_spin_common)

        self.dur_spin_common = QSpinBox()
        self.dur_spin_common.setRange(20, 1000)
        self.dur_spin_common.setSingleStep(10)
        self.dur_spin_common.setValue(150)
        self.dur_spin_common.valueChanged.connect(self._reprocess_compare_files)
        form_common.addRow("Min duration (ms):", self.dur_spin_common)

        self.gap_spin_common = QSpinBox()
        self.gap_spin_common.setRange(0, 1000)
        self.gap_spin_common.setSingleStep(10)
        self.gap_spin_common.setValue(300)
        self.gap_spin_common.valueChanged.connect(self._reprocess_compare_files)
        form_common.addRow("Merge gap (ms):", self.gap_spin_common)

        cop_layout.addWidget(self.common_onset_widget)

        self.split_onset_widget = QWidget()
        split_layout = QVBoxLayout(self.split_onset_widget)
        split_layout.setContentsMargins(0, 5, 0, 0)

        # File A
        lbl_a = QLabel("File A (Blue):")
        lbl_a.setStyleSheet("font-weight: bold; color: blue;")
        split_layout.addWidget(lbl_a)

        form_a = QFormLayout()
        self.k_spin_a = QDoubleSpinBox()
        self.k_spin_a.setRange(0.1, 2.5)
        self.k_spin_a.setSingleStep(0.05)
        self.k_spin_a.setValue(K)
        self.k_spin_a.valueChanged.connect(self._reprocess_compare_files)
        form_a.addRow("K (A):", self.k_spin_a)

        self.dur_spin_a = QSpinBox()
        self.dur_spin_a.setRange(20, 1000)
        self.dur_spin_a.setSingleStep(10)
        self.dur_spin_a.setValue(150)
        self.dur_spin_a.valueChanged.connect(self._reprocess_compare_files)
        form_a.addRow("Min dur A (ms):", self.dur_spin_a)

        self.gap_spin_a = QSpinBox()
        self.gap_spin_a.setRange(0, 1000)
        self.gap_spin_a.setSingleStep(10)
        self.gap_spin_a.setValue(300)
        self.gap_spin_a.valueChanged.connect(self._reprocess_compare_files)
        form_a.addRow("Gap A (ms):", self.gap_spin_a)
        split_layout.addLayout(form_a)

        # File B
        lbl_b = QLabel("File B (Red):")
        lbl_b.setStyleSheet("font-weight: bold; color: red;")
        split_layout.addWidget(lbl_b)

        form_b = QFormLayout()
        self.k_spin_b = QDoubleSpinBox()
        self.k_spin_b.setRange(0.1, 2.5)
        self.k_spin_b.setSingleStep(0.05)
        self.k_spin_b.setValue(K)
        self.k_spin_b.valueChanged.connect(self._reprocess_compare_files)
        form_b.addRow("K (B):", self.k_spin_b)

        self.dur_spin_b = QSpinBox()
        self.dur_spin_b.setRange(20, 1000)
        self.dur_spin_b.setSingleStep(10)
        self.dur_spin_b.setValue(150)
        self.dur_spin_b.valueChanged.connect(self._reprocess_compare_files)
        form_b.addRow("Min dur B (ms):", self.dur_spin_b)

        self.gap_spin_b = QSpinBox()
        self.gap_spin_b.setRange(0, 1000)
        self.gap_spin_b.setSingleStep(10)
        self.gap_spin_b.setValue(300)
        self.gap_spin_b.valueChanged.connect(self._reprocess_compare_files)
        form_b.addRow("Gap B (ms):", self.gap_spin_b)
        split_layout.addLayout(form_b)

        cop_layout.addWidget(self.split_onset_widget)
        self.split_onset_widget.setVisible(False)

        self.comp_reset_params_btn = QPushButton("Reset defaults")
        self.comp_reset_params_btn.setEnabled(False)
        self.comp_reset_params_btn.clicked.connect(self._reset_compare_onset_params)
        cop_layout.addWidget(self.comp_reset_params_btn)

        left.addWidget(self.comp_onset_group)

        self.comp_stats_group = QGroupBox("Statistics (File A vs B)")
        self.comp_stats_layout = QVBoxLayout(self.comp_stats_group)
        self.comp_stats_layout.addWidget(QLabel("load both files to see statistics"))
        left.addWidget(self.comp_stats_group)
        left.addStretch()
        root_layout.addLayout(left, stretch=0)

        # Right Panel
        right = QVBoxLayout()
        right.setSpacing(10)
        comp_plot_toolbar = QHBoxLayout()
        comp_plot_toolbar.addStretch()

        self.comp_save_btn = QPushButton("Save plot...")
        self.comp_save_btn.setEnabled(False)
        self.comp_save_btn.clicked.connect(self._save_compare_plot)
        comp_plot_toolbar.addWidget(self.comp_save_btn)

        right.addLayout(comp_plot_toolbar)

        self.comp_scroll = QScrollArea()
        self.comp_scroll.setWidgetResizable(True)
        self.comp_plot_container = QWidget()
        self.comp_plot_inner = QVBoxLayout(self.comp_plot_container)
        self.comp_scroll.setWidget(self.comp_plot_container)

        right.addWidget(self.comp_scroll, stretch=1)
        log_group = QGroupBox("Log")
        lg = QVBoxLayout(log_group)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(80)
        lg.addWidget(self.log)
        right.addWidget(log_group)
        root_layout.addLayout(right, stretch=1)

    def _log(self, text):
        """Append a message to the comparison activity log."""
        self.log.append(text)
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())

    def _on_link_onset_toggled(self, checked):
        """Switch between shared and independent onset parameters."""
        self.common_onset_widget.setVisible(checked)
        self.split_onset_widget.setVisible(not checked)
        self._log(f"Onset parameters link: {'Enabled' if checked else 'Disabled'}")

        if not checked:
            self.k_spin_a.setValue(
                default_k_for_exercise(self.info_a["exercise_key"])
                if getattr(self, "info_a", None) else self.k_spin_common.value()
            )
            self.k_spin_b.setValue(
                default_k_for_exercise(self.info_b["exercise_key"])
                if getattr(self, "info_b", None) else self.k_spin_common.value()
            )

            self.dur_spin_a.setValue(self.dur_spin_common.value())
            self.dur_spin_b.setValue(self.dur_spin_common.value())

            self.gap_spin_a.setValue(self.gap_spin_common.value())
            self.gap_spin_b.setValue(self.gap_spin_common.value())

        self._reprocess_compare_files()

    def _reprocess_compare_files(self):
        """Reprocess both loaded files with their active onset parameters."""
        if not hasattr(self, 'path_a') or not hasattr(self, 'path_b'):
            return

        if self.link_onset_cb.isChecked():
            k_a = k_b = self.k_spin_common.value()
            dur_a = dur_b = self.dur_spin_common.value()
            gap_a = gap_b = self.gap_spin_common.value()
        else:
            k_a = self.k_spin_a.value()
            dur_a = self.dur_spin_a.value()
            gap_a = self.gap_spin_a.value()

            k_b = self.k_spin_b.value()
            dur_b = self.dur_spin_b.value()
            gap_b = self.gap_spin_b.value()

        try:
            if hasattr(self, 'path_a') and self.path_a:
                self.emg_a, self.contractions_a, self.features_a, _ = process_file(
                    self.path_a, k=k_a, min_duration=dur_a, min_gap_ms=gap_a
                )
            if hasattr(self, 'path_b') and self.path_b:
                self.emg_b, self.contractions_b, self.features_b, _ = process_file(
                    self.path_b, k=k_b, min_duration=dur_b, min_gap_ms=gap_b
                )

            self._log(f"Reprocessed files (A: K={k_a}, dur={dur_a}ms, gap={gap_a}ms | B: K={k_b}, dur={dur_b}ms, gap={gap_b}ms)")
            curr_view = getattr(self, 'current_compare_view', 'compare_onset')
            self._switch_compare_view(curr_view)
            self._update_compare_stats()

        except Exception as e:
            self._log(f"Error reprocessing compare files: {e}")
            print(f"Error reprocessing compare files: {e}")

    def _load_compare_file(self, target):
        """Load and process an EMG file into comparison slot A or B."""
        path, _ = QFileDialog.getOpenFileName(self, f"Open CSV for File {target}", "", "CSV files (*.csv)")
        if not path:
            return

        try:
            filename = os.path.basename(path)
            info = pattern_parser(path)
            label_text = f"{target}: {info['participant']}\n{info['exercise']}"

            if target == "A":
                self.path_a = path
                self.info_a = info
                self.file_a_label.setText(label_text)
                self._log(f"Loaded File A: {filename}")
            else:
                self.path_b = path
                self.info_b = info
                self.file_b_label.setText(label_text)
                self._log(f"Loaded File B: {filename}")

            for btn in self.comp_nav_buttons.values():
                btn.setEnabled(True)
            self.comp_reset_params_btn.setEnabled(True)

            gap_val = 300 if "przysiad" in path.lower() else 100
            default_k = default_k_for_exercise(info["exercise_key"])

            self.k_spin_common.blockSignals(True)
            self.dur_spin_common.blockSignals(True)
            self.gap_spin_common.blockSignals(True)

            loaded_infos = [
                getattr(self, info_name, None)
                for info_name in ("info_a", "info_b")
                if getattr(self, info_name, None)
            ]
            common_k = (
                SQUAT_K if all(
                    default_k_for_exercise(loaded_info["exercise_key"]) != K
                    for loaded_info in loaded_infos
                ) else K
            )
            self.k_spin_common.setValue(common_k)
            self.dur_spin_common.setValue(150)
            self.gap_spin_common.setValue(gap_val)

            self.k_spin_common.blockSignals(False)
            self.dur_spin_common.blockSignals(False)
            self.gap_spin_common.blockSignals(False)

            target_k_spin = self.k_spin_a if target == "A" else self.k_spin_b
            target_k_spin.blockSignals(True)
            target_k_spin.setValue(default_k)
            target_k_spin.blockSignals(False)

            self._reprocess_compare_files()

        except Exception as e:
            self._log(f"Error loading compare file {target}: {e}")
            print(f"Error loading compare file {target}: {e}")

    def _switch_compare_view(self, view):
        """Render the selected comparison plot or feature table."""
        self.current_compare_view = view
        self.comp_save_btn.setEnabled(True)

        while self.comp_plot_inner.count():
            item = self.comp_plot_inner.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if view == "compare_onset":
            widget = plot_compare_onset_interactive(self.emg_a, self.emg_b)
            widget.setMinimumHeight(520)
            self.comp_plot_inner.addWidget(widget)
            self.current_compare_fig = plot_compare_onset(self.emg_a, self.emg_b)

        elif view == "overlay_ensemble":
            prof_a = ensemble_averaging(self.contractions_a) if self.contractions_a else None
            prof_b = ensemble_averaging(self.contractions_b) if self.contractions_b else None

            widget = plot_compare_signals_and_ensemble_averaging_interactive(self.emg_a, self.emg_b, prof_a, prof_b)
            widget.setMinimumHeight(480)
            self.comp_plot_inner.addWidget(widget)
            self.current_compare_fig = plot_compare_signals_and_ensemble_averaging(self.emg_a, self.emg_b, prof_a,
                                                                                   prof_b)

        elif view == "feature_comparison":
            selector_layout = QHBoxLayout()
            selector_layout.addWidget(QLabel("Select feature for trend chart:"))

            self.feature_combo = QComboBox()
            self.feature_combo.addItems(["RMS", "MAV", "ZCR", "WL", "MNF", "MDF"])

            if not hasattr(self, 'selected_feature') or not self.selected_feature:
                self.selected_feature = self.feature_combo.currentText()
            else:
                self.feature_combo.setCurrentText(self.selected_feature)

            self.feature_combo.currentTextChanged.connect(self._on_feature_changed)
            selector_layout.addWidget(self.feature_combo)
            selector_layout.addStretch()

            selector_widget = QWidget()
            selector_widget.setLayout(selector_layout)
            self.comp_plot_inner.addWidget(selector_widget)

            curr_feat = self.feature_combo.currentText()
            self.selected_feature = curr_feat
            self.trend_widget = plot_compare_feature_trend_interactive(self.features_a, self.features_b,
                                                                       feature_name=curr_feat)
            self.trend_widget.setMinimumHeight(350)
            self.comp_plot_inner.addWidget(self.trend_widget)

            table_widget = create_feature_comparison_table(self.features_a, self.features_b)
            self.comp_plot_inner.addWidget(table_widget)

            self.current_compare_fig = plot_compare_feature_trend(self.features_a, self.features_b,
                                                                  feature_name=curr_feat)
        self._update_compare_stats()

    def _on_feature_changed(self, feature_name):
        """Update the trend plot after selecting a different feature."""
        self.selected_feature = feature_name

        new_trend = plot_compare_feature_trend_interactive(self.features_a, self.features_b, feature_name=feature_name)
        new_trend.setMinimumHeight(350)

        self.comp_plot_inner.replaceWidget(self.trend_widget, new_trend)
        self.trend_widget.deleteLater()
        self.trend_widget = new_trend

        self.current_compare_fig = plot_compare_feature_trend(
            self.features_a,
            self.features_b,
            feature_name=feature_name
        )

    def _update_compare_stats(self):
        """Refresh comparison statistics for the active view."""
        curr_view = getattr(self, 'current_compare_view', 'compare_onset')

        if curr_view == "feature_comparison":
            self.comp_stats_group.setVisible(False)
            return

        self.comp_stats_group.setVisible(True)

        while self.comp_stats_layout.count():
            item = self.comp_stats_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                while item.layout().count():
                    sub = item.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        if self.emg_a is None or self.emg_b is None:
            self.comp_stats_layout.addWidget(QLabel("load both files to see statistics"))
            return

        prof_a = ensemble_averaging(self.contractions_a) if self.contractions_a else None
        prof_b = ensemble_averaging(self.contractions_b) if self.contractions_b else None

        stats_list = COMPARE_STATISTICS.get(curr_view, [])

        for label, fn in stats_list:
            try:
                val_str = fn(self.emg_a, self.emg_b, self.features_a, self.features_b, prof_a, prof_b)
            except Exception:
                val_str = "—"

            row = QHBoxLayout()
            row.addWidget(QLabel(f"{label}:"))
            val_lbl = QLabel(val_str)
            val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
            row.addWidget(val_lbl)
            self.comp_stats_layout.addLayout(row)

    def _reset_compare_onset_params(self):
        """Restore default onset parameters for both comparison files."""
        default_gap = 100
        if (hasattr(self, 'path_a') and self.path_a and "przysiad" in self.path_a.lower()) or \
                (hasattr(self, 'path_b') and self.path_b and "przysiad" in self.path_b.lower()):
            default_gap = 300

        loaded_infos = [
            getattr(self, info_name, None)
            for info_name in ("info_a", "info_b")
            if getattr(self, info_name, None)
        ]
        default_k = (
            SQUAT_K
            if loaded_infos and all(
                default_k_for_exercise(info["exercise_key"]) != K
                for info in loaded_infos
            )
            else K
        )

        for spin in [self.k_spin_common, self.dur_spin_common, self.gap_spin_common,
                     self.k_spin_a, self.dur_spin_a, self.gap_spin_a,
                     self.k_spin_b, self.dur_spin_b, self.gap_spin_b]:
            spin.blockSignals(True)

        self.k_spin_common.setValue(default_k)
        self.dur_spin_common.setValue(150)
        self.gap_spin_common.setValue(default_gap)

        self.k_spin_a.setValue(
            default_k_for_exercise(self.info_a["exercise_key"])
            if getattr(self, "info_a", None) else K
        )
        self.dur_spin_a.setValue(150)
        self.gap_spin_a.setValue(default_gap)

        self.k_spin_b.setValue(
            default_k_for_exercise(self.info_b["exercise_key"])
            if getattr(self, "info_b", None) else K
        )
        self.dur_spin_b.setValue(150)
        self.gap_spin_b.setValue(default_gap)

        self.link_onset_cb.blockSignals(True)
        self.link_onset_cb.setChecked(True)
        self.common_onset_widget.setVisible(True)
        self.split_onset_widget.setVisible(False)
        self.link_onset_cb.blockSignals(False)

        for spin in [self.k_spin_common, self.dur_spin_common, self.gap_spin_common,
                     self.k_spin_a, self.dur_spin_a, self.gap_spin_a,
                     self.k_spin_b, self.dur_spin_b, self.gap_spin_b]:
            spin.blockSignals(False)

        self._reprocess_compare_files()

    def _save_compare_plot(self):
        """Save the current comparison plot to disk."""
        if not hasattr(self, 'current_compare_fig') or self.current_compare_fig is None:
            self._log("No active plot to save.")
            return

        if hasattr(self, 'path_a') and hasattr(self, 'path_b') and self.path_a and self.path_b:
            try:
                info_a = pattern_parser(self.path_a)
                info_b = pattern_parser(self.path_b)

                participant = info_a['participant']
                limb_str = f"{info_a['limb'].replace(' ', '_')}_limb" if "limb" not in info_a['limb'] else info_a['limb'].replace(' ', '_')
                signal_type = info_a['signal_type']

                ex_a = info_a.get('exercise_key', info_a['exercise'])
                if info_a.get('exercise_variant') is not None:
                    ex_a = f"{ex_a}{info_a['exercise_variant']}"

                ex_b = info_b.get('exercise_key', info_b['exercise'])
                if info_b.get('exercise_variant') is not None:
                    ex_b = f"{ex_b}{info_b['exercise_variant']}"

                view_key = getattr(self, 'current_compare_view', 'compare')
                if hasattr(self, 'selected_feature') and view_key == "feature_comparison":
                    view_key = f"{view_key}_{self.selected_feature}"

                default_name = (
                    f"{participant}_"
                    f"{limb_str}_"
                    f"{signal_type}_"
                    f"{ex_a}_vs_{ex_b}_"
                    f"{view_key}"
                )
            except Exception:
                default_name = f"compare_{getattr(self, 'current_compare_view', 'plot')}"
        else:
            default_name = f"compare_{getattr(self, 'current_compare_view', 'plot')}"

        path, _ = QFileDialog.getSaveFileName(
            self, "Save Compare Plot", default_name, "PNG (*.png);;PDF (*.pdf);;SVG (*.svg);;EPS (*.eps)"
        )
        if not path:
            return

        try:
            self.current_compare_fig.savefig(path, dpi=150, bbox_inches="tight")
            self._log(f"Saved plot to: {os.path.basename(path)}")
        except Exception as e:
            self._log(f"Error saving comparison plot: {e}")
            print(f"Error saving comparison plot: {e}")