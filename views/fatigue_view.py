from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt


class FatigueView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        lay = QVBoxLayout(self)
        top = QHBoxLayout()

        back_btn = QPushButton("← Back to start")
        back_btn.setObjectName("BackButton")
        back_btn.clicked.connect(lambda: self.main_window.switch_to_view("start_view"))

        top.addWidget(back_btn)
        top.addStretch()
        lay.addLayout(top)

        label = QLabel("Fatigue over time - coming in the next step")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(label, stretch=1)