from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt

# Style moderne pour l'application
MODERN_STYLE = """
QMainWindow {
    background-color: #f5f6fa;
}

QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
}

QPushButton {
    background-color: #2196F3;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 14px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #1976D2;
}

QPushButton:pressed {
    background-color: #0D47A1;
}

QPushButton:disabled {
    background-color: #BDBDBD;
}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QPlainTextEdit {
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    padding: 6px;
    background-color: white;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {
    border: 2px solid #2196F3;
}

QTableWidget {
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    background-color: white;
    gridline-color: #F0F0F0;
}

QTableWidget::item {
    padding: 5px;
}

QTableWidget::item:selected {
    background-color: #E3F2FD;
    color: black;
}

QHeaderView::section {
    background-color: #F5F5F5;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #E0E0E0;
    font-weight: bold;
}

QTabWidget::pane {
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    background-color: white;
}

QTabBar::tab {
    background-color: #F5F5F5;
    padding: 8px 16px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: white;
    border-bottom: 2px solid #2196F3;
}

QMenuBar {
    background-color: white;
    border-bottom: 1px solid #E0E0E0;
}

QMenuBar::item {
    padding: 6px 10px;
}

QMenuBar::item:selected {
    background-color: #E3F2FD;
}

QMenu {
    background-color: white;
    border: 1px solid #E0E0E0;
}

QMenu::item {
    padding: 6px 20px;
}

QMenu::item:selected {
    background-color: #E3F2FD;
}

QStatusBar {
    background-color: white;
    border-top: 1px solid #E0E0E0;
}

QScrollBar:vertical {
    border: none;
    background-color: #F5F5F5;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #BDBDBD;
    border-radius: 5px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9E9E9E;
}

/* Style pour les cartes du dashboard */
.dashboard-card {
    background-color: white;
    border-radius: 8px;
    padding: 16px;
    border: 1px solid #E0E0E0;
}

.dashboard-card-title {
    font-size: 14px;
    color: #757575;
    margin-bottom: 8px;
}

.dashboard-card-value {
    font-size: 28px;
    font-weight: bold;
    color: #2196F3;
}

/* Style pour les alertes stock faible */
.low-stock-row {
    background-color: #FFEBEE;
    color: #C62828;
}

/* Style pour le menu latéral */
.sidebar {
    background-color: #263238;
    min-width: 200px;
}

.sidebar QPushButton {
    background-color: transparent;
    color: #B0BEC5;
    text-align: left;
    padding: 12px 16px;
    border-radius: 0;
    font-weight: normal;
}

.sidebar QPushButton:hover {
    background-color: #37474F;
    color: white;
}

.sidebar QPushButton:checked {
    background-color: #2196F3;
    color: white;
}
"""

# Thème sombre optionnel (pour plus tard)
DARK_STYLE = """
QMainWindow {
    background-color: #263238;
}

QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    color: #ECEFF1;
}

QPushButton {
    background-color: #37474F;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
}

QPushButton:hover {
    background-color: #455A64;
}

QPushButton:pressed {
    background-color: #1E88E5;
}

QLineEdit, QComboBox, QSpinBox {
    background-color: #37474F;
    border: 1px solid #546E7A;
    color: white;
}

QTableWidget {
    background-color: #37474F;
    color: white;
    gridline-color: #546E7A;
}

QHeaderView::section {
    background-color: #1E88E5;
    color: white;
}
"""