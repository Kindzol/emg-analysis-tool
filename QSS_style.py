"""Application-wide Qt stylesheet."""

STYLE = """
/* Main window background and default fonts */
QMainWindow, QWidget {
    background-color: #FFFFFF;
    color: #1A1A1A;
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
}

/* Main header */
QLabel#MainTitle {
    font-size: 28px;
    font-weight: bold;
    color: #9E0008;
    margin-bottom: 20px;
}

/* QGroupBox frames */
QGroupBox {
    background-color: #f8f8f8;
    border: 1px solid #9E0008;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 12px;
    font-weight: bold;
    color: #9E0008;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 8px;
    left: 10px;
    background-color: none;
    color: #9E0008;
    border: none;
}

/* Default buttons */
QPushButton {
    background-color: #FFFFFF;
    border: 1px solid #9E0008;
    border-radius: 6px;
    padding: 7px 14px;
    color: #9E0008;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #9E0008;
    color: #FFFFFF;
    border: 1px solid #9E0008;
}

QPushButton:pressed {
    background-color: #7A0006;
    color: #FFFFFF;
}

QPushButton:disabled {
    background-color: #F5F5F5;
    border: 1px solid #D8B8BA;
    color: #B0B0B0;
}

/* Mode buttons on the start page */
QPushButton[class="mode-card"] {
    background-color: #FFFFFF;
    border: 1px solid #9E0008;
    border-radius: 10px;
    font-size: 14px;
    font-weight: bold;
    color: #9E0008;
    padding: 16px;
    text-align: center;
}

QPushButton[class="mode-card"]:hover {
    background-color: #9E0008;
    color: #FFFFFF;
    border: 1px solid #9E0008;
}

/* Back button */
QPushButton#BackButton {
    background-color: transparent;
    border: none;
    color: #9E0008;
    font-weight: bold;
    font-size: 14px;
    padding: 4px 8px;
}

QPushButton#BackButton:hover {
    text-decoration: underline;
}


/* Table styling */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #9E0008;
    border-radius: 6px;
    gridline-color: #E0E0E0;
    color: #1A1A1A;
}

QTableWidget::item:selected {
    background-color: #F8E6E7;
    color: #9E0008;
    font-weight: bold;
}

QHeaderView::section:horizontal {
    background-color: #F8F8F8;
    color: #9E0008;
    font-weight: bold;
    border: none;
    border-bottom: 1px solid #9E0008;
    border-right: 1px solid #E0E0E0;
    padding: 6px;
}

/* Console / log field */
QTextEdit {
    background-color: #FFFFFF;
    color: #1A1A1A;
    border: 1px solid #9E0008;
    border-radius: 6px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
    padding: 6px;
}

/* Scroll area */
QScrollArea {
    border: 1px solid #9E0008;
    border-radius: 8px;
    background-color: #FFFFFF;
}

/* Transparent label background */
QLabel {
    background-color: transparent;
    border: none;
}

/* Frame titles */
QGroupBox::title {
    background-color: none;
    color: #9E0008;
    border: none;
}
"""