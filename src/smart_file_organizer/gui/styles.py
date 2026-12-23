
APP_STYLE = """
/* =========================================================
   SMART FILE ORGANIZER PRO
   Obsidian Black + Electric Blue Design System
   ========================================================= */

/* GLOBAL */
QMainWindow,
QWidget {
    background-color: #0B0F17;
    color: #E6EAF2;
    font-family: "Segoe UI";
    font-size: 10pt;
}

QMainWindow {
    background-color: #0B0F17;
}

QStackedWidget {
    background-color: #0B0F17;
}

QLabel {
    background-color: transparent;
    padding-top: 2px;
    padding-bottom: 2px;
}

/* TYPOGRAPHY */
QLabel#AppTitle {
    color: #60A5FA;
    font-size: 19pt;
    font-weight: bold;
    padding-top: 5px;
    padding-bottom: 5px;
}

QLabel#PageTitle {
    color: #F8FAFC;
    font-size: 24pt;
    font-weight: bold;
    padding-top: 4px;
    padding-bottom: 4px;
}

QLabel#Subtitle {
    color: #94A3B8;
    font-size: 9pt;
    padding-top: 3px;
    padding-bottom: 3px;
}

QLabel#CardTitle {
    color: #94A3B8;
    font-size: 9pt;
    font-weight: 600;
}

QLabel#CardValue {
    color: #F8FAFC;
    font-size: 17pt;
    font-weight: bold;
    padding-top: 4px;
    padding-bottom: 4px;
}

/* SIDEBAR */
QFrame#Sidebar {
    background-color: #101725;
    border-right: 1px solid #202C3D;
}

QFrame#Sidebar QPushButton {
    background-color: transparent;
    color: #A8B4C7;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 12px 14px;
    text-align: left;
    font-size: 10pt;
    font-weight: 600;
}

QFrame#Sidebar QPushButton:hover {
    background-color: #1A2940;
    color: #F8FAFC;
}

QFrame#Sidebar QPushButton:checked {
    background-color: #17345B;
    color: #75B7FF;
    border: 1px solid #24518A;
}

/* BUTTONS */
QPushButton {
    background-color: #1A2638;
    color: #DCE5F2;
    border: 1px solid #2A3A50;
    border-radius: 8px;
    padding: 10px 15px;
    min-height: 18px;
    text-align: center;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #243650;
    border-color: #3B587C;
    color: #FFFFFF;
}

QPushButton:pressed {
    background-color: #14243A;
}

QPushButton:checked {
    background-color: #1D4ED8;
    color: #FFFFFF;
    border-color: #3B82F6;
}

QPushButton:disabled {
    background-color: #151D2A;
    color: #596579;
    border-color: #202B3A;
}

QPushButton#PrimaryButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid #3B82F6;
    border-radius: 8px;
    padding: 11px 18px;
    font-weight: bold;
}

QPushButton#PrimaryButton:hover {
    background-color: #3478F6;
    border-color: #60A5FA;
}

QPushButton#PrimaryButton:pressed {
    background-color: #1D4ED8;
}

QPushButton#PrimaryButton:disabled {
    background-color: #243653;
    color: #8496B1;
    border-color: #304461;
}

/* CONTENT CARDS */
QFrame#ContentCard {
    background-color: #121D2D;
    border: 1px solid #26364B;
    border-radius: 12px;
}

/* INPUT FIELDS */
QLineEdit,
QComboBox {
    background-color: #111C2B;
    color: #E6EDF7;
    border: 1px solid #2B3B52;
    border-radius: 8px;
    padding: 10px 12px;
    min-height: 18px;
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
}

QLineEdit:hover,
QComboBox:hover {
    border-color: #45658B;
}

QLineEdit:focus,
QComboBox:focus {
    border: 1px solid #3B82F6;
    background-color: #142238;
}

QLineEdit:disabled,
QComboBox:disabled {
    background-color: #151D2A;
    color: #64748B;
    border-color: #263244;
}

QLineEdit::placeholder {
    color: #718096;
}

/* COMBO BOX */
QComboBox {
    padding-right: 30px;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid #2B3B52;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
}

QComboBox QAbstractItemView {
    background-color: #152236;
    color: #E6EDF7;
    border: 1px solid #344A67;
    selection-background-color: #1D4ED8;
    selection-color: #FFFFFF;
    outline: none;
    padding: 5px;
}

/* CHECKBOXES */
QCheckBox {
    background-color: transparent;
    color: #C9D4E3;
    spacing: 9px;
    padding-top: 5px;
    padding-bottom: 5px;
}

QCheckBox:hover {
    color: #FFFFFF;
}

QCheckBox:disabled {
    color: #64748B;
}

QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 4px;
    background-color: #111C2B;
    border: 1px solid #40516A;
}

QCheckBox::indicator:hover {
    border-color: #60A5FA;
}

QCheckBox::indicator:checked {
    background-color: #2563EB;
    border: 1px solid #60A5FA;
}

QCheckBox::indicator:disabled {
    background-color: #1A2638;
    border-color: #303E52;
}

/* TABLES */
QTableWidget {
    background-color: #101A29;
    alternate-background-color: #142033;
    color: #DCE5F2;
    border: 1px solid #26364B;
    border-radius: 9px;
    gridline-color: #202D40;
    selection-background-color: #1C3D68;
    selection-color: #FFFFFF;
    outline: none;
}

QTableWidget::item {
    padding: 9px 8px;
    border-bottom: 1px solid #202D40;
}

QTableWidget::item:hover {
    background-color: #1A2B42;
}

QTableWidget::item:selected {
    background-color: #1C3D68;
    color: #FFFFFF;
}

QHeaderView::section {
    background-color: #172438;
    color: #9FB4CF;
    border: none;
    border-bottom: 1px solid #30445F;
    padding: 11px 9px;
    font-weight: bold;
}

QTableCornerButton::section {
    background-color: #172438;
    border: none;
}

/* SCROLL AREAS */
QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #101725;
    width: 10px;
    margin: 3px 2px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #34445B;
    min-height: 28px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background-color: #4B6484;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
    border: none;
}

QScrollBar:horizontal {
    background-color: #101725;
    height: 10px;
    margin: 2px 3px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #34445B;
    min-width: 28px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #4B6484;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0px;
    border: none;
}

/* MESSAGE BOXES */
QMessageBox {
    background-color: #111C2B;
}

QMessageBox QLabel {
    color: #E6EDF7;
    min-width: 280px;
}

QMessageBox QPushButton {
    min-width: 75px;
}

/* TOOL TIPS */
QToolTip {
    background-color: #1A2940;
    color: #F1F5F9;
    border: 1px solid #3B587C;
    border-radius: 5px;
    padding: 6px 8px;
}
"""
