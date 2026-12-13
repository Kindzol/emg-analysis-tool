"""Start screen for choosing an EMG analysis mode."""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

class StartView(QWidget):
    """Present navigation cards for the available analysis modes."""

    def __init__(self, main_window):
        """Initialize the start screen and keep a reference to the main window."""
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        """Build the title and analysis-mode navigation cards."""
        lay = QVBoxLayout(self)
        lay.addStretch()

        title = QLabel("EMG Analysis Tool")
        title.setObjectName("MainTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        row = QHBoxLayout()
        row.addStretch()
        modes = [
            ("Single file\nsignal, onset, parameters", "single_view"),
            ("Compare two files\nbefore/after, with/without load", "compare_view"),
            ("Fatigue over time\ntypes of training, failure", "fatigue_view"),
        ]
        for text, attr in modes:
            btn = QPushButton(text)
            btn.setProperty("class", "mode-card")
            btn.setMinimumSize(260, 130)
            btn.clicked.connect(lambda checked, a=attr: self.main_window.switch_to_view(a))
            row.addWidget(btn)
        row.addStretch()
        lay.addLayout(row)
        lay.addStretch()