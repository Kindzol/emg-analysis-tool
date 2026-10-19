# import io
# import sys
# from PyQt6.QtWidgets import (
#     QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog,
#     QLabel, QTextEdit, QScrollArea, QGroupBox, QStackedWidget, QFormLayout, QSpinBox, QDoubleSpinBox, QComboBox,
#     QCheckBox
# )
# from PyQt6.QtCore import Qt
# from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
#
# from QSS_style import STYLE
# from config import STATISTICS, VIEW_NAMES, K, COMPARE_STATISTICS
# from pattern_parser import pattern_parser
# from processing import process_file, ensemble_averaging
# from plots import (
#     plot_raw_vs_filtered_interactive, plot_raw_vs_filtered,
#     rectified_emg_interactive, rectified_emg,
#     plot_onset_detection_interactive, plot_onset_detection,
#     plot_time_domain_interactive, plot_time_domain,
#     plot_frequency_domain_interactive, plot_frequency_domain,
#     plot_compare_signals_and_ensemble_averaging_interactive,
#     plot_compare_feature_trend_interactive, plot_compare_onset_interactive, plot_compare_feature_trend,
#     plot_compare_onset, plot_compare_signals_and_ensemble_averaging
# )
# from tables import create_feature_comparison_table
#
#
# class EMGApp(QMainWindow):
#     def __init__(self):
#         super().__init__()
#         self.setWindowTitle("EMG Analysis Tool")
#         self.setMinimumSize(1100, 700)
#         self.emg = None
#         self.features_df = None
#         self.nav_buttons = {}
#         self.current_fig = None
#         self.current_view = None
#         self.parsed_info = None
#         self.current_filepath = None
#
#         self.stack = QStackedWidget()
#         self.setCentralWidget(self.stack)
#
#         self.start_page = self._build_start_page()
#         self.single_page = self._build_single_page()
#         self.compare_page = self._build_compare_page()
#         self.fatigue_page = self._placeholder_page("Fatigue over time - coming in the next step")
#         for page in (self.start_page, self.single_page, self.compare_page, self.fatigue_page):
#             self.stack.addWidget(page)
#         self.stack.setCurrentWidget(self.start_page)
#
#     def _build_single_page(self):
#         root = QWidget()
#         root_layout = QHBoxLayout(root)
#         root_layout.setContentsMargins(12, 12, 12, 12)
#         root_layout.setSpacing(12)
#
#         left = QVBoxLayout()
#         left.setSpacing(10)
#         left.addWidget(self._back_button())
#
#         # Group: File
#         file_group = QGroupBox("File")
#         fg = QVBoxLayout(file_group)
#         load_btn = QPushButton("Load CSV...")
#         load_btn.clicked.connect(self._load_file)
#         self.file_label = QLabel("no file loaded")
#         self.file_label.setWordWrap(True)
#         fg.addWidget(load_btn)
#         fg.addWidget(self.file_label)
#         left.addWidget(file_group)
#
#         # Group: Views
#         views_group = QGroupBox("Views")
#         vg = QVBoxLayout(views_group)
#         for key, text in [("raw", "Raw vs Filtered"),
#                           ("rectified", "Rectified EMG"),
#                           ("onset", "Onset Detection"),
#                           ("time features", "Time Domain Features"),
#                           ("frequency features", "Frequency Domain Features")]:
#             btn = QPushButton(text)
#             btn.setEnabled(False)
#             btn.clicked.connect(lambda checked, k=key: self._switch_view(k))
#             vg.addWidget(btn)
#             self.nav_buttons[key] = btn
#
#         left.addWidget(views_group)
#
#         # Group: Onset Parameters
#         onset_params_group = QGroupBox("Onset Parameters")
#         op_layout = QFormLayout(onset_params_group)
#
#         self.k_spin = QDoubleSpinBox()
#         self.k_spin.setRange(0.1, 2.5)
#         self.k_spin.setSingleStep(0.05)
#         self.k_spin.setValue(K)
#         self.k_spin.setEnabled(False)
#         self.k_spin.valueChanged.connect(self._reprocess_current_file)
#         op_layout.addRow("Threshold K:", self.k_spin)
#
#         self.min_dur_spin = QSpinBox()
#         self.min_dur_spin.setRange(20, 1000)
#         self.min_dur_spin.setSingleStep(10)
#         self.min_dur_spin.setValue(150)
#         self.min_dur_spin.setEnabled(False)
#         self.min_dur_spin.valueChanged.connect(self._reprocess_current_file)
#         op_layout.addRow("Min duration (ms):", self.min_dur_spin)
#
#         self.min_gap_spin = QSpinBox()
#         self.min_gap_spin.setRange(0, 1000)
#         self.min_gap_spin.setSingleStep(10)
#         self.min_gap_spin.setValue(100)
#         self.min_gap_spin.setEnabled(False)
#         self.min_gap_spin.valueChanged.connect(self._reprocess_current_file)
#         op_layout.addRow("Merge gap (ms):", self.min_gap_spin)
#
#         # Reset
#         self.reset_params_btn = QPushButton("Reset defaults")
#         self.reset_params_btn.setEnabled(False)
#         self.reset_params_btn.clicked.connect(self._reset_onset_params)
#         op_layout.addRow(self.reset_params_btn)
#
#         left.addWidget(onset_params_group)
#
#         # Group: Statistics
#         self.stats_group = QGroupBox("Statistics")
#         self.stats_layout = QVBoxLayout(self.stats_group)
#         self.stats_layout.addWidget(QLabel("load a file to see statistics"))
#         left.addWidget(self.stats_group)
#
#         left.addStretch()
#         root_layout.addLayout(left, stretch=0)
#
#         right = QVBoxLayout()
#         right.setSpacing(10)
#
#         self.scroll = QScrollArea()
#         self.scroll.setWidgetResizable(False)
#         self.plot_container = QWidget()
#         self.plot_inner = QVBoxLayout(self.plot_container)
#         self.plot_inner.setContentsMargins(0, 0, 0, 0)
#         self.scroll.setWidget(self.plot_container)
#
#         plot_toolbar = QHBoxLayout()
#         plot_toolbar.addStretch()
#         self.save_btn = QPushButton("Save plot...")
#         self.save_btn.setEnabled(False)
#         self.save_btn.clicked.connect(self._save_plot)
#         plot_toolbar.addWidget(self.save_btn)
#         right.addLayout(plot_toolbar)
#
#         right.addWidget(self.scroll, stretch=1)
#
#         log_group = QGroupBox("Log")
#         lg = QVBoxLayout(log_group)
#         self.log = QTextEdit()
#         self.log.setReadOnly(True)
#         self.log.setFixedHeight(80)
#         lg.addWidget(self.log)
#         right.addWidget(log_group)
#
#         root_layout.addLayout(right, stretch=1)
#         return root
#
#     def _build_compare_page(self):
#         page = QWidget()
#         root_layout = QHBoxLayout(page)
#         root_layout.setContentsMargins(12, 12, 12, 12)
#         root_layout.setSpacing(12)
#
#         # Left panel
#         left = QVBoxLayout()
#         left.setSpacing(10)
#         left.addWidget(self._back_button())
#
#         # Files selection group
#         files_group = QGroupBox("Compare Files")
#         files_group.setMinimumWidth(300)
#         fg = QVBoxLayout(files_group)
#
#         load_a_btn = QPushButton("Load File A (Blue)...")
#         load_a_btn.clicked.connect(lambda: self._load_compare_file("A"))
#         self.file_a_label = QLabel("A: no file loaded")
#         self.file_a_label.setWordWrap(True)
#
#         load_b_btn = QPushButton("Load File B (Red)...")
#         load_b_btn.clicked.connect(lambda: self._load_compare_file("B"))
#         self.file_b_label = QLabel("B: no file loaded")
#         self.file_b_label.setWordWrap(True)
#
#         fg.addWidget(load_a_btn)
#         fg.addWidget(self.file_a_label)
#         fg.addWidget(load_b_btn)
#         fg.addWidget(self.file_b_label)
#         left.addWidget(files_group)
#
#         # Views group
#         comp_views_group = QGroupBox("Comparison Views")
#         cvg = QVBoxLayout(comp_views_group)
#         self.comp_nav_buttons = {}
#
#         views = [
#             ("compare_onset", "Onset Detection"),
#             ("overlay_ensemble", "Overlay and Profile View"),
#             ("feature_comparison", "Feature Comparison")
#         ]
#
#         for key, text in views:
#             btn = QPushButton(text)
#             btn.setEnabled(False)
#             btn.clicked.connect(lambda checked, k=key: self._switch_compare_view(k))
#             cvg.addWidget(btn)
#             self.comp_nav_buttons[key] = btn
#
#         left.addWidget(comp_views_group)
#
#         self.comp_onset_group = QGroupBox("Onset Parameters")
#         cop_layout = QVBoxLayout(self.comp_onset_group)
#
#         self.link_onset_cb = QCheckBox("Link parameters for A and B")
#         self.link_onset_cb.setChecked(True)
#         self.link_onset_cb.toggled.connect(self._on_link_onset_toggled)
#         cop_layout.addWidget(self.link_onset_cb)
#
#         self.common_onset_widget = QWidget()
#         form_common = QFormLayout(self.common_onset_widget)
#         form_common.setContentsMargins(0, 5, 0, 0)
#
#         self.k_spin_common = QDoubleSpinBox()
#         self.k_spin_common.setRange(0.1, 2.5)
#         self.k_spin_common.setSingleStep(0.05)
#         self.k_spin_common.setValue(K)
#         self.k_spin_common.valueChanged.connect(self._reprocess_compare_files)
#         form_common.addRow("Threshold K:", self.k_spin_common)
#
#         self.dur_spin_common = QSpinBox()
#         self.dur_spin_common.setRange(20, 1000)
#         self.dur_spin_common.setSingleStep(10)
#         self.dur_spin_common.setValue(150)
#         self.dur_spin_common.valueChanged.connect(self._reprocess_compare_files)
#         form_common.addRow("Min duration (ms):", self.dur_spin_common)
#
#         self.gap_spin_common = QSpinBox()
#         self.gap_spin_common.setRange(0, 1000)
#         self.gap_spin_common.setSingleStep(10)
#         self.gap_spin_common.setValue(300)
#         self.gap_spin_common.valueChanged.connect(self._reprocess_compare_files)
#         form_common.addRow("Merge gap (ms):", self.gap_spin_common)
#
#         cop_layout.addWidget(self.common_onset_widget)
#
#         self.split_onset_widget = QWidget()
#         split_layout = QVBoxLayout(self.split_onset_widget)
#         split_layout.setContentsMargins(0, 5, 0, 0)
#
#         # File A
#         lbl_a = QLabel("File A (Blue):")
#         lbl_a.setStyleSheet("font-weight: bold; color: blue;")
#         split_layout.addWidget(lbl_a)
#
#         form_a = QFormLayout()
#         self.k_spin_a = QDoubleSpinBox()
#         self.k_spin_a.setRange(0.1, 2.5)
#         self.k_spin_a.setSingleStep(0.05)
#         self.k_spin_a.setValue(K)
#         self.k_spin_a.valueChanged.connect(self._reprocess_compare_files)
#         form_a.addRow("K (A):", self.k_spin_a)
#
#         self.dur_spin_a = QSpinBox()
#         self.dur_spin_a.setRange(20, 1000)
#         self.dur_spin_a.setSingleStep(10)
#         self.dur_spin_a.setValue(150)
#         self.dur_spin_a.valueChanged.connect(self._reprocess_compare_files)
#         form_a.addRow("Min dur A (ms):", self.dur_spin_a)
#
#         self.gap_spin_a = QSpinBox()
#         self.gap_spin_a.setRange(0, 1000)
#         self.gap_spin_a.setSingleStep(10)
#         self.gap_spin_a.setValue(300)
#         self.gap_spin_a.valueChanged.connect(self._reprocess_compare_files)
#         form_a.addRow("Gap A (ms):", self.gap_spin_a)
#         split_layout.addLayout(form_a)
#
#         # File B
#         lbl_b = QLabel("File B (Red):")
#         lbl_b.setStyleSheet("font-weight: bold; color: red;")
#         split_layout.addWidget(lbl_b)
#
#         form_b = QFormLayout()
#         self.k_spin_b = QDoubleSpinBox()
#         self.k_spin_b.setRange(0.1, 2.5)
#         self.k_spin_b.setSingleStep(0.05)
#         self.k_spin_b.setValue(K)
#         self.k_spin_b.valueChanged.connect(self._reprocess_compare_files)
#         form_b.addRow("K (B):", self.k_spin_b)
#
#         self.dur_spin_b = QSpinBox()
#         self.dur_spin_b.setRange(20, 1000)
#         self.dur_spin_b.setSingleStep(10)
#         self.dur_spin_b.setValue(150)
#         self.dur_spin_b.valueChanged.connect(self._reprocess_compare_files)
#         form_b.addRow("Min dur B (ms):", self.dur_spin_b)
#
#         self.gap_spin_b = QSpinBox()
#         self.gap_spin_b.setRange(0, 1000)
#         self.gap_spin_b.setSingleStep(10)
#         self.gap_spin_b.setValue(300)
#         self.gap_spin_b.valueChanged.connect(self._reprocess_compare_files)
#         form_b.addRow("Gap B (ms):", self.gap_spin_b)
#         split_layout.addLayout(form_b)
#
#         cop_layout.addWidget(self.split_onset_widget)
#         self.split_onset_widget.setVisible(False)
#
#         self.comp_reset_params_btn = QPushButton("Reset defaults")
#         self.comp_reset_params_btn.setEnabled(False)
#         self.comp_reset_params_btn.clicked.connect(self._reset_compare_onset_params)
#         cop_layout.addWidget(self.comp_reset_params_btn)
#
#         left.addWidget(self.comp_onset_group)
#
#         self.comp_stats_group = QGroupBox("Statistics (File A vs B)")
#         self.comp_stats_layout = QVBoxLayout(self.comp_stats_group)
#         self.comp_stats_layout.addWidget(QLabel("load both files to see statistics"))
#         left.addWidget(self.comp_stats_group)
#         left.addStretch()
#         root_layout.addLayout(left, stretch=0)
#
#         # Right Panel
#         right = QVBoxLayout()
#         right.setSpacing(10)
#         comp_plot_toolbar = QHBoxLayout()
#         comp_plot_toolbar.addStretch()
#
#         self.comp_save_btn = QPushButton("Save plot...")
#         self.comp_save_btn.setEnabled(False)
#         self.comp_save_btn.clicked.connect(self._save_compare_plot)
#         comp_plot_toolbar.addWidget(self.comp_save_btn)
#
#         right.addLayout(comp_plot_toolbar)
#
#         self.comp_scroll = QScrollArea()
#         self.comp_scroll.setWidgetResizable(True)
#         self.comp_plot_container = QWidget()
#         self.comp_plot_inner = QVBoxLayout(self.comp_plot_container)
#         self.comp_scroll.setWidget(self.comp_plot_container)
#
#         right.addWidget(self.comp_scroll, stretch=1)
#         root_layout.addLayout(right, stretch=1)
#
#         self.emg_a = self.emg_b = None
#         self.contractions_a = self.contractions_b = None
#         self.features_a = self.features_b = None
#
#         return page
#
#     def _on_link_onset_toggled(self, checked):
#         self.common_onset_widget.setVisible(checked)
#         self.split_onset_widget.setVisible(not checked)
#
#         if not checked:
#             self.k_spin_a.setValue(self.k_spin_common.value())
#             self.k_spin_b.setValue(self.k_spin_common.value())
#
#             self.dur_spin_a.setValue(self.dur_spin_common.value())
#             self.dur_spin_b.setValue(self.dur_spin_common.value())
#
#             self.gap_spin_a.setValue(self.gap_spin_common.value())
#             self.gap_spin_b.setValue(self.gap_spin_common.value())
#
#         self._reprocess_compare_files()
#
#     def _reprocess_compare_files(self):
#         if not hasattr(self, 'path_a') or not hasattr(self, 'path_b'):
#             return
#
#         if self.link_onset_cb.isChecked():
#             k_a = k_b = self.k_spin_common.value()
#             dur_a = dur_b = self.dur_spin_common.value()
#             gap_a = gap_b = self.gap_spin_common.value()
#         else:
#             k_a = self.k_spin_a.value()
#             dur_a = self.dur_spin_a.value()
#             gap_a = self.gap_spin_a.value()
#
#             k_b = self.k_spin_b.value()
#             dur_b = self.dur_spin_b.value()
#             gap_b = self.gap_spin_b.value()
#
#         try:
#             if hasattr(self, 'path_a') and self.path_a:
#                 self.emg_a, self.contractions_a, self.features_a, _ = process_file(
#                     self.path_a, k=k_a, min_duration=dur_a, min_gap_ms=gap_a
#                 )
#             if hasattr(self, 'path_b') and self.path_b:
#                 self.emg_b, self.contractions_b, self.features_b, _ = process_file(
#                     self.path_b, k=k_b, min_duration=dur_b, min_gap_ms=gap_b
#                 )
#
#             curr_view = getattr(self, 'current_compare_view', 'compare_onset')
#             self._switch_compare_view(curr_view)
#             self._update_compare_stats()
#
#         except Exception as e:
#             self._log(f"Error reprocessing compare files: {e}")
#
#     def _load_compare_file(self, target):
#         path, _ = QFileDialog.getOpenFileName(self, f"Open CSV for File {target}", "", "CSV files (*.csv)")
#         if not path:
#             return
#
#         try:
#             if target == "A":
#                 self.path_a = path
#                 info = pattern_parser(path)
#                 self.file_a_label.setText(f"A: {info['participant']} - {info['exercise']}")
#             else:
#                 self.path_b = path
#                 info = pattern_parser(path)
#                 self.file_b_label.setText(f"B: {info['participant']} - {info['exercise']}")
#
#             for btn in self.comp_nav_buttons.values():
#                 btn.setEnabled(True)
#             self.comp_reset_params_btn.setEnabled(True)
#
#             gap_val = 300 if "przysiad" in path.lower() else 100
#
#             self.k_spin_common.blockSignals(True)
#             self.dur_spin_common.blockSignals(True)
#             self.gap_spin_common.blockSignals(True)
#
#             self.k_spin_common.setValue(K)
#             self.dur_spin_common.setValue(150)
#             self.gap_spin_common.setValue(gap_val)
#
#             self.k_spin_common.blockSignals(False)
#             self.dur_spin_common.blockSignals(False)
#             self.gap_spin_common.blockSignals(False)
#
#             self._reprocess_compare_files()
#
#         except Exception as e:
#             self._log(f"Error loading compare file {target}: {e}")
#
#     def _switch_compare_view(self, view):
#         self.current_compare_view = view
#         self.comp_save_btn.setEnabled(True)
#
#         while self.comp_plot_inner.count():
#             item = self.comp_plot_inner.takeAt(0)
#             if item.widget():
#                 item.widget().deleteLater()
#
#         if view == "compare_onset":
#             widget = plot_compare_onset_interactive(self.emg_a, self.emg_b)
#             widget.setMinimumHeight(520)
#             self.comp_plot_inner.addWidget(widget)
#             self.current_compare_fig = plot_compare_onset(self.emg_a, self.emg_b)
#
#         elif view == "overlay_ensemble":
#             prof_a = ensemble_averaging(self.contractions_a) if self.contractions_a else None
#             prof_b = ensemble_averaging(self.contractions_b) if self.contractions_b else None
#
#             widget = plot_compare_signals_and_ensemble_averaging_interactive(self.emg_a, self.emg_b, prof_a, prof_b)
#             widget.setMinimumHeight(480)
#             self.comp_plot_inner.addWidget(widget)
#             self.current_compare_fig = plot_compare_signals_and_ensemble_averaging(self.emg_a, self.emg_b, prof_a, prof_b)
#
#
#         elif view == "feature_comparison":
#             selector_layout = QHBoxLayout()
#             selector_layout.addWidget(QLabel("Select feature for trend chart:"))
#
#             self.feature_combo = QComboBox()
#             self.feature_combo.addItems(["RMS", "MAV", "ZCR", "WL", "MNF", "MDF"])
#
#             if not hasattr(self, 'selected_feature') or not self.selected_feature:
#
#                 self.selected_feature = self.feature_combo.currentText()
#
#             else:
#
#                 self.feature_combo.setCurrentText(self.selected_feature)
#
#             self.feature_combo.currentTextChanged.connect(self._on_feature_changed)
#             selector_layout.addWidget(self.feature_combo)
#             selector_layout.addStretch()
#
#             selector_widget = QWidget()
#             selector_widget.setLayout(selector_layout)
#             self.comp_plot_inner.addWidget(selector_widget)
#
#             curr_feat = self.feature_combo.currentText()
#
#             self.selected_feature = curr_feat
#             self.trend_widget = plot_compare_feature_trend_interactive(self.features_a, self.features_b, feature_name=curr_feat)
#             self.trend_widget.setMinimumHeight(350)
#             self.comp_plot_inner.addWidget(self.trend_widget)
#
#             table_widget = create_feature_comparison_table(self.features_a, self.features_b)
#             self.comp_plot_inner.addWidget(table_widget)
#
#             self.current_compare_fig = plot_compare_feature_trend(self.features_a, self.features_b, feature_name=curr_feat)
#
#     def _on_feature_changed(self, feature_name):
#         self.selected_feature = feature_name
#
#         new_trend = plot_compare_feature_trend_interactive(self.features_a, self.features_b, feature_name=feature_name)
#         new_trend.setMinimumHeight(350)
#
#         self.comp_plot_inner.replaceWidget(self.trend_widget, new_trend)
#         self.trend_widget.deleteLater()
#         self.trend_widget = new_trend
#
#         self.current_compare_fig = plot_compare_feature_trend(
#             self.features_a,
#             self.features_b,
#             feature_name=feature_name
#         )
#
#     def _update_stats(self, view):
#         while self.stats_layout.count():
#             item = self.stats_layout.takeAt(0)
#             if item.widget():
#                 item.widget().deleteLater()
#             elif item.layout():
#                 while item.layout().count():
#                     sub = item.layout().takeAt(0)
#                     if sub.widget():
#                         sub.widget().deleteLater()
#
#         if self.emg is None or view not in STATISTICS:
#             self.stats_layout.addWidget(QLabel("load a file to see statistics"))
#             return
#
#         for label, fn in STATISTICS[view]:
#             try:
#                 value = fn(self.emg, self.features_df)
#             except Exception:
#                 value = "—"
#             row = QHBoxLayout()
#             row.addWidget(QLabel(f"{label}:"))
#             val_lbl = QLabel(str(value))
#             val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
#             row.addWidget(val_lbl)
#             self.stats_layout.addLayout(row)
#
#     def _update_compare_stats(self):
#         while self.comp_stats_layout.count():
#             item = self.comp_stats_layout.takeAt(0)
#             if item.widget():
#                 item.widget().deleteLater()
#             elif item.layout():
#                 while item.layout().count():
#                     sub = item.layout().takeAt(0)
#                     if sub.widget():
#                         sub.widget().deleteLater()
#
#         if not self.contractions_a or not self.contractions_b:
#             self.comp_stats_layout.addWidget(QLabel("load both files to see statistics"))
#             return
#
#         prof_a = ensemble_averaging(self.contractions_a)
#         prof_b = ensemble_averaging(self.contractions_b)
#
#         for label, fn in COMPARE_STATISTICS:
#             try:
#                 val_str = fn(prof_a, prof_b)
#             except Exception:
#                 val_str = "—"
#
#             row = QHBoxLayout()
#             row.addWidget(QLabel(f"{label}:"))
#             val_lbl = QLabel(val_str)
#             val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
#             row.addWidget(val_lbl)
#             self.comp_stats_layout.addLayout(row)
#
#     def _log(self, text):
#         self.log.append(text)
#         self.log.verticalScrollBar().setValue(
#             self.log.verticalScrollBar().maximum())
#
#     def _load_file(self):
#         path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV files (*.csv)")
#         if not path:
#             return
#
#         self.current_filepath = path
#         name = path.split("/")[-1]
#         self._log(f"loading: {path}")
#         self.save_btn.setEnabled(True)
#
#         self.k_spin.setEnabled(True)
#         self.min_dur_spin.setEnabled(True)
#         self.min_gap_spin.setEnabled(True)
#         self.reset_params_btn.setEnabled(True)
#
#         self.k_spin.blockSignals(True)
#         self.min_dur_spin.blockSignals(True)
#         self.min_gap_spin.blockSignals(True)
#
#         self.k_spin.setValue(K)
#         self.min_dur_spin.setValue(150)
#         if "przysiad" in path.lower():
#             self.min_gap_spin.setValue(300)
#         else:
#             self.min_gap_spin.setValue(100)
#
#         self.k_spin.blockSignals(False)
#         self.min_dur_spin.blockSignals(False)
#         self.min_gap_spin.blockSignals(False)
#
#         try:
#             self.emg, contractions, self.features_df, removed = process_file(
#                 path,
#                 k=self.k_spin.value(),
#                 min_duration=self.min_dur_spin.value(),
#                 min_gap_ms=self.min_gap_spin.value()
#             )
#             self._log(f"detected {len(contractions)} contractions")
#             self._log(f"removed {removed} rows of padding, {len(self.emg)} rows remaining")
#             self._log("done.")
#
#             info = pattern_parser(path)
#             self.file_label.setText(
#                 f"Patient: {info['participant']} "
#                 f"\nLimb: {info['limb']}  "
#                 f"\nSignal type: {info['signal_type']}  "
#                 f"\nType of exercise: {info['exercise']}"
#             )
#             self.parsed_info = info
#
#             for btn in self.nav_buttons.values():
#                 btn.setEnabled(True)
#
#             if self.current_view is None:
#                 self._switch_view("raw")
#             else:
#                 self._switch_view(self.current_view)
#
#         except Exception as e:
#             self._log(f"error: {e}")
#
#     def _reprocess_current_file(self):
#         if not self.current_filepath:
#             return
#
#         k_val = self.k_spin.value()
#         dur_val = self.min_dur_spin.value()
#         gap_val = self.min_gap_spin.value()
#
#         try:
#             self.emg, contractions, self.features_df, _ = process_file(
#                 self.current_filepath,
#                 k=k_val,
#                 min_duration=dur_val,
#                 min_gap_ms=gap_val
#             )
#             self._log(f"reprocessed: K={k_val:.2f}, min_dur={dur_val}ms, gap={gap_val}ms -> detected {len(contractions)} contractions")
#
#             if self.current_view:
#                 self._switch_view(self.current_view)
#         except Exception as e:
#             self._log(f"error reprocessing: {e}")
#
#     def _reset_onset_params(self):
#         if not self.current_filepath:
#             return
#
#         self.k_spin.blockSignals(True)
#         self.min_dur_spin.blockSignals(True)
#         self.min_gap_spin.blockSignals(True)
#
#         self.k_spin.setValue(K)
#         self.min_dur_spin.setValue(150)
#
#         if "przysiad" in self.current_filepath.lower():
#             self.min_gap_spin.setValue(300)
#         else:
#             self.min_gap_spin.setValue(100)
#
#         self.k_spin.blockSignals(False)
#         self.min_dur_spin.blockSignals(False)
#         self.min_gap_spin.blockSignals(False)
#
#         self._reprocess_current_file()
#
#     def _reset_compare_onset_params(self):
#         default_gap = 100
#         if (hasattr(self, 'path_a') and self.path_a and "przysiad" in self.path_a.lower()) or \
#                 (hasattr(self, 'path_b') and self.path_b and "przysiad" in self.path_b.lower()):
#             default_gap = 300
#
#         for spin in [self.k_spin_common, self.dur_spin_common, self.gap_spin_common,
#                      self.k_spin_a, self.dur_spin_a, self.gap_spin_a,
#                      self.k_spin_b, self.dur_spin_b, self.gap_spin_b]:
#             spin.blockSignals(True)
#
#         self.k_spin_common.setValue(K)
#         self.dur_spin_common.setValue(150)
#         self.gap_spin_common.setValue(default_gap)
#
#         self.k_spin_a.setValue(K)
#         self.dur_spin_a.setValue(150)
#         self.gap_spin_a.setValue(default_gap)
#
#         self.k_spin_b.setValue(K)
#         self.dur_spin_b.setValue(150)
#         self.gap_spin_b.setValue(default_gap)
#
#         self.link_onset_cb.blockSignals(True)
#         self.link_onset_cb.setChecked(True)
#         self.common_onset_widget.setVisible(True)
#         self.split_onset_widget.setVisible(False)
#         self.link_onset_cb.blockSignals(False)
#
#         for spin in [self.k_spin_common, self.dur_spin_common, self.gap_spin_common,
#                      self.k_spin_a, self.dur_spin_a, self.gap_spin_a,
#                      self.k_spin_b, self.dur_spin_b, self.gap_spin_b]:
#             spin.blockSignals(False)
#
#         self._reprocess_compare_files()
#
#     def _switch_view(self, view):
#         self.current_view = view
#         self._update_stats(view)
#         if view == "raw":
#             self._show_interactive(
#                 plot_raw_vs_filtered_interactive(self.emg),
#                 plot_raw_vs_filtered(self.emg),
#                 min_height=500
#             )
#         elif view == "rectified":
#             self._show_interactive(
#                 rectified_emg_interactive(self.emg),
#                 rectified_emg(self.emg),
#                 min_height=500
#             )
#         elif view == "onset":
#             self._show_interactive(
#                 plot_onset_detection_interactive(self.emg),
#                 plot_onset_detection(self.emg),
#                 min_height=500
#             )
#         elif view == "time features":
#             self._show_interactive(
#                 plot_time_domain_interactive(self.emg, self.features_df),
#                 plot_time_domain(self.emg, self.features_df),
#                 min_height=900
#             )
#         elif view == "frequency features":
#             self._show_interactive(
#                 plot_frequency_domain_interactive(self.emg, self.features_df),
#                 plot_frequency_domain(self.emg, self.features_df),
#                 min_height=500
#             )
#
#     def _show_plot(self, fig, fixed_height=None):
#         self.current_fig = fig
#         while self.plot_inner.count():
#             item = self.plot_inner.takeAt(0)
#             if item.widget():
#                 item.widget().deleteLater()
#
#         dpi = fig.get_dpi()
#         w = int(fig.get_figwidth() * dpi)
#         h = int(fig.get_figheight() * dpi)
#
#         canvas = FigureCanvas(fig)
#         canvas.setFixedSize(w, h)
#         self.plot_container.setFixedSize(w, h)
#         self.scroll.setWidgetResizable(False)
#
#         self.plot_inner.addWidget(canvas)
#         canvas.draw()
#
#     def _save_plot(self):
#         if self.current_fig is None:
#             return
#
#         if self.parsed_info and self.current_view:
#             info = self.parsed_info
#
#             view_str = VIEW_NAMES.get(self.current_view, self.current_view)
#
#             limb_str = info.get('limb_key', info['limb'])
#             exercise_str = info.get('exercise_key', info['exercise'])
#
#             if info.get('exercise_variant') is not None:
#                 exercise_str = f"{exercise_str}{info['exercise_variant']}"
#
#             default_name = (
#                 f"{info['participant']}_"
#                 f"{limb_str}_"
#                 f"{info['signal_type']}_"
#                 f"{exercise_str}_"
#                 f"{view_str}"
#             )
#         else:
#             default_name = "emg_plot"
#
#         path, _ = QFileDialog.getSaveFileName(
#             self, "Save plot", default_name, "PNG (*.png);;PDF (*.pdf);;SVG (*.svg);;EPS (*.eps)"
#         )
#         if not path:
#             return
#
#         try:
#             self.current_fig.savefig(path, dpi=150, bbox_inches="tight")
#             self._log(f"saved: {path}")
#         except Exception as e:
#             self._log(f"error saving: {e}")
#
#     def _save_compare_plot(self):
#         if not hasattr(self, 'current_compare_fig') or self.current_compare_fig is None:
#             return
#
#         if hasattr(self, 'path_a') and hasattr(self, 'path_b') and self.path_a and self.path_b:
#             try:
#                 info_a = pattern_parser(self.path_a)
#                 info_b = pattern_parser(self.path_b)
#
#                 participant = info_a['participant']
#                 limb_str = info_a.get('limb_key', info_a['limb'])
#                 signal_type = info_a['signal_type']
#
#                 ex_a = info_a.get('exercise_key', info_a['exercise'])
#                 if info_a.get('exercise_variant') is not None:
#                     ex_a = f"{ex_a}{info_a['exercise_variant']}"
#
#                 ex_b = info_b.get('exercise_key', info_b['exercise'])
#                 if info_b.get('exercise_variant') is not None:
#                     ex_b = f"{ex_b}{info_b['exercise_variant']}"
#
#                 view_key = getattr(self, 'current_compare_view', 'compare')
#                 if hasattr(self, 'selected_feature') and view_key == "feature_comparison":
#                     view_key = f"{view_key}_{self.selected_feature}"
#
#                 default_name = (
#                     f"{participant}_"
#                     f"{limb_str}_"
#                     f"{signal_type}_"
#                     f"{ex_a}_vs_{ex_b}_"
#                     f"{view_key}"
#                 )
#             except Exception:
#                 default_name = f"compare_{getattr(self, 'current_compare_view', 'plot')}"
#         else:
#             default_name = f"compare_{getattr(self, 'current_compare_view', 'plot')}"
#
#         path, _ = QFileDialog.getSaveFileName(
#             self, "Save Compare Plot", default_name, "PNG (*.png);;PDF (*.pdf);;SVG (*.svg);;EPS (*.eps)"
#         )
#         if not path:
#             return
#
#         try:
#             self.current_compare_fig.savefig(path, dpi=150, bbox_inches="tight")
#             self._log(f"Saved comparison plot: {path}")
#         except Exception as e:
#             self._log(f"Error saving comparison plot: {e}")
#
#     def _show_interactive(self, widget, fig, min_height=500):
#         while self.plot_inner.count():
#             item = self.plot_inner.takeAt(0)
#             if item.widget():
#                 item.widget().deleteLater()
#
#         buf = io.BytesIO()
#         fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
#         self._fig_buffer = buf
#         self.current_fig = fig
#
#         self.scroll.setWidgetResizable(True)
#         self.plot_container.setMinimumSize(0, 0)
#         widget.setMinimumHeight(min_height)
#         self.plot_inner.addWidget(widget)
#
#     def _back_button(self):
#         btn = QPushButton("← Back to start")
#         btn.setObjectName("BackButton")
#         btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.start_page))
#         return btn
#
#     def _placeholder_page(self, text):
#         page = QWidget()
#         lay = QVBoxLayout(page)
#         top = QHBoxLayout()
#         top.addWidget(self._back_button())
#         top.addStretch()
#         lay.addLayout(top)
#         label = QLabel(text)
#         label.setAlignment(Qt.AlignmentFlag.AlignCenter)
#         lay.addWidget(label, stretch=1)
#         return page
#
#     def _build_start_page(self):
#         page = QWidget()
#         lay = QVBoxLayout(page)
#         lay.addStretch()
#
#         title = QLabel("EMG Analysis Tool")
#         title.setObjectName("MainTitle")
#         title.setAlignment(Qt.AlignmentFlag.AlignCenter)
#         lay.addWidget(title)
#
#         row = QHBoxLayout()
#         row.addStretch()
#         modes = [
#             ("Single file\nsignal, onset, parameters", "single_page"),
#             ("Compare two files\nbefore/after, with/without load", "compare_page"),
#             ("Fatigue over time\ntypes of training, failure", "fatigue_page"),
#         ]
#         for text, attr in modes:
#             btn = QPushButton(text)
#             btn.setProperty("class", "mode-card")
#             btn.setMinimumSize(260, 130)
#             btn.clicked.connect(lambda checked, a=attr: self.stack.setCurrentWidget(getattr(self, a)))
#             row.addWidget(btn)
#         row.addStretch()
#         lay.addLayout(row)
#         lay.addStretch()
#         return page
#
# def run():
#     app = QApplication(sys.argv)
#     app.setStyle("Fusion")
#     app.setStyleSheet(STYLE)
#     window = EMGApp()
#     window.show()
#     sys.exit(app.exec())