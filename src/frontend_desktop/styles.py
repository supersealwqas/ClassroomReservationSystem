STYLESHEET = """
/* ===== Global ===== */
QMainWindow, QDialog {
    background-color: #f0f2f5;
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 13px;
}

QWidget {
    color: #1f2937;
}

/* ===== Tab Widget ===== */
QTabWidget::pane {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    margin-top: -1px;
}

QTabBar::tab {
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-bottom: none;
    padding: 10px 24px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-size: 13px;
    color: #6b7280;
}

QTabBar::tab:selected {
    background: #ffffff;
    color: #2563eb;
    font-weight: bold;
    border-bottom: 2px solid #2563eb;
}

QTabBar::tab:hover:!selected {
    background: #e5e7eb;
    color: #374151;
}

/* ===== Buttons ===== */
QPushButton {
    background-color: #2563eb;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 500;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #1d4ed8;
}

QPushButton:pressed {
    background-color: #1e40af;
}

QPushButton:disabled {
    background-color: #93c5fd;
    color: #dbeafe;
}

QPushButton[cssClass="danger"] {
    background-color: #dc2626;
}

QPushButton[cssClass="danger"]:hover {
    background-color: #b91c1c;
}

QPushButton[cssClass="outline"] {
    background-color: transparent;
    color: #374151;
    border: 1px solid #d1d5db;
}

QPushButton[cssClass="outline"]:hover {
    background-color: #f3f4f6;
    border-color: #9ca3af;
}

QPushButton[cssClass="success"] {
    background-color: #16a34a;
}

QPushButton[cssClass="success"]:hover {
    background-color: #15803d;
}

QPushButton[cssClass="small"] {
    padding: 5px 12px;
    font-size: 12px;
    min-height: 16px;
}

/* ===== Inputs ===== */
QLineEdit, QComboBox, QDateEdit {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    min-height: 20px;
    selection-background-color: #bfdbfe;
}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
    border-color: #2563eb;
    outline: none;
}

QLineEdit:hover, QComboBox:hover, QDateEdit:hover {
    border-color: #9ca3af;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #6b7280;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    selection-background-color: #dbeafe;
    selection-color: #1e40af;
    padding: 4px;
}

QDateEdit::drop-down {
    border: none;
    width: 30px;
}

/* ===== Table ===== */
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    gridline-color: #f3f4f6;
    selection-background-color: #dbeafe;
    selection-color: #1e40af;
    font-size: 13px;
}

QTableWidget::item {
    padding: 8px 12px;
    border-bottom: 1px solid #f3f4f6;
}

QTableWidget::item:selected {
    background-color: #dbeafe;
    color: #1e40af;
}

QHeaderView::section {
    background-color: #f9fafb;
    color: #374151;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #e5e7eb;
    border-right: 1px solid #f3f4f6;
}

QHeaderView::section:hover {
    background-color: #f3f4f6;
}

QHeaderView::section:last {
    border-right: none;
}

/* ===== Group Box ===== */
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    margin-top: 12px;
    padding: 20px 16px 12px 16px;
    font-weight: 600;
    font-size: 14px;
    color: #374151;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    background-color: #2563eb;
    color: white;
    border-radius: 4px;
    margin-left: 12px;
    margin-top: -2px;
}

/* ===== Radio Button ===== */
QRadioButton {
    spacing: 8px;
    font-size: 13px;
    color: #374151;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid #d1d5db;
    background: #ffffff;
}

QRadioButton::indicator:hover {
    border-color: #2563eb;
}

QRadioButton::indicator:checked {
    border-color: #2563eb;
    background: qradialgradient(spread:pad, cx:0.5, cy:0.5, radius:0.4,
        fx:0.5, fy:0.5, stop:0 #2563eb, stop:0.8 #2563eb, stop:0.81 #ffffff);
}

/* ===== Status Bar ===== */
QStatusBar {
    background-color: #ffffff;
    color: #6b7280;
    border-top: 1px solid #e5e7eb;
    padding: 4px 16px;
    font-size: 12px;
}

/* ===== Labels ===== */
QLabel {
    color: #374151;
    font-size: 13px;
}

QLabel[cssClass="title"] {
    font-size: 18px;
    font-weight: 700;
    color: #111827;
}

QLabel[cssClass="subtitle"] {
    font-size: 14px;
    font-weight: 600;
    color: #374151;
}

QLabel[cssClass="muted"] {
    color: #9ca3af;
    font-size: 12px;
}

/* ===== Scrollbar ===== */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #d1d5db;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #9ca3af;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background: transparent;
    height: 8px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background: #d1d5db;
    border-radius: 4px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background: #9ca3af;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
}

/* ===== Message Box ===== */
QMessageBox {
    background-color: #ffffff;
}

QMessageBox QLabel {
    font-size: 13px;
    min-width: 250px;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* ===== Input Dialog ===== */
QInputDialog QLabel {
    font-size: 13px;
}

QInputDialog QLineEdit {
    font-size: 13px;
}

/* ===== Calendar ===== */
QCalendarWidget {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
}

QCalendarWidget QToolButton {
    color: #374151;
    background: transparent;
    border: none;
    border-radius: 4px;
    padding: 6px;
    font-size: 13px;
    font-weight: 600;
}

QCalendarWidget QToolButton:hover {
    background: #f3f4f6;
}

QCalendarWidget QAbstractItemView {
    selection-background-color: #2563eb;
    selection-color: white;
    font-size: 13px;
}
"""
