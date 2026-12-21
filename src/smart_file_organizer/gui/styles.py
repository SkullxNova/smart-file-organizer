
APP_STYLE = """
QMainWindow {
    background-color: #0B0F19;
}

QWidget {
    color: #E5E7EB;
    font-family: "Segoe UI";
    font-size: 10pt;
}

QLabel {
    padding-top: 2px;
    padding-bottom: 2px;
}

QFrame#Sidebar {
    background-color: #111827;
    border-right: 1px solid #1F2937;
}

QLabel#AppTitle {
    color: #60A5FA;
    font-size: 19pt;
    font-weight: bold;
    padding-top: 4px;
    padding-bottom: 4px;
}

QLabel#PageTitle {
    color: #F9FAFB;
    font-size: 22pt;
    font-weight: bold;
    padding-top: 4px;
    padding-bottom: 4px;
}

QLabel#Subtitle {
    color: #9CA3AF;
    font-size: 10pt;
    padding-top: 3px;
    padding-bottom: 3px;
}

QPushButton {
    background-color: #1F2937;
    color: #D1D5DB;
    border: none;
    border-radius: 7px;
    padding: 11px 14px;
    text-align: left;
}

QPushButton:hover {
    background-color: #273449;
    color: #FFFFFF;
}

QPushButton:checked {
    background-color: #1D4ED8;
    color: #FFFFFF;
}

QPushButton#PrimaryButton {
    background-color: #2563EB;
    color: white;
    font-weight: bold;
    padding: 12px 18px;
}

QPushButton#PrimaryButton:hover {
    background-color: #1D4ED8;
}

QFrame#ContentCard {
    background-color: #151E2E;
    border: 1px solid #263449;
    border-radius: 12px;
}

QLabel#CardTitle {
    color: #9CA3AF;
    font-size: 10pt;
    padding-top: 3px;
    padding-bottom: 3px;
}

QLabel#CardValue {
    color: #F9FAFB;
    font-size: 23pt;
    font-weight: bold;
    padding-top: 4px;
    padding-bottom: 4px;
}

QCheckBox {
    spacing: 8px;
    padding-top: 4px;
    padding-bottom: 4px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #111827;
    width: 10px;
    margin: 2px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #374151;
    min-height: 25px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background-color: #4B5563;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}
"""
