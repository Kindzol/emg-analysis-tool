"""Qt table widgets used to present EMG feature comparisons."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox
)

def create_feature_comparison_table(features_a, features_b):
    """Create a table comparing mean feature values and percentage changes."""
    metrics = ["RMS", "MAV", "ZCR", "WL", "MNF", "MDF"]

    table = QTableWidget()
    table.setRowCount(len(metrics))
    table.setColumnCount(4)
    table.setHorizontalHeaderLabels(["Feature", "File A (Mean ± SD)", "File B (Mean ± SD)", "Change (Δ%)"])
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    table.verticalHeader().setVisible(False)

    for row, feature in enumerate(metrics):
        item_feat = QTableWidgetItem(feature)
        item_feat.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        table.setItem(row, 0, item_feat)

        # Values file A
        if features_a is not None and not features_a.empty and feature in features_a.columns:
            m_a, s_a = features_a[feature].mean(), features_a[feature].std()
            val_a_str = f"{m_a:.3f} ± {s_a:.3f}"
        else:
            m_a, val_a_str = None, "—"

        item_a = QTableWidgetItem(val_a_str)
        item_a.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        table.setItem(row, 1, item_a)

        # Values file B
        if features_b is not None and not features_b.empty and feature in features_b.columns:
            m_b, s_b = features_b[feature].mean(), features_b[feature].std()
            val_b_str = f"{m_b:.3f} ± {s_b:.3f}"
        else:
            m_b, val_b_str = None, "—"

        item_b = QTableWidgetItem(val_b_str)
        item_b.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        table.setItem(row, 2, item_b)

        # change %
        if m_a is not None and m_b is not None and m_a != 0:
            diff_pct = ((m_b - m_a) / m_a) * 100
            diff_str = f"{diff_pct:+.1f}%"
        else:
            diff_str = "—"

        item_diff = QTableWidgetItem(diff_str)
        item_diff.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        table.setItem(row, 3, item_diff)

    table.setMinimumHeight(240)
    return table
