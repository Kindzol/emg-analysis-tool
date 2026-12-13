"""Application entry point and top-level window for the EMG analysis tool."""

import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from QSS_style import STYLE
from views import StartView, SingleView, CompareView, FatigueView

class EMGApp(QMainWindow):
    """Create and manage the application's stacked analysis views."""

    def __init__(self):
        """Initialize the main window and register all analysis views."""
        super().__init__()
        self.setWindowTitle("EMG Analysis Tool")
        self.setMinimumSize(1100, 700)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.views = {
            "start_view": StartView(self),
            "single_view": SingleView(self),
            "compare_view": CompareView(self),
            "fatigue_view": FatigueView(self)
        }

        for view in self.views.values():
            self.stack.addWidget(view)

        self.switch_to_view("start_view")

    def switch_to_view(self, view_name):
        """Switch the central stacked widget to the named view.

        Args:
            view_name: Key identifying a registered view.
        """
        if view_name in self.views:
            self.stack.setCurrentWidget(self.views[view_name])


def run():
    """Configure QApplication and start the event loop."""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = EMGApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run()