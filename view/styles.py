from config import COLORS, FONT_FAMILY

GLOBAL_STYLE = f"""
    * {{
        font-family: {FONT_FAMILY}, "Microsoft YaHei", "SimHei", sans-serif;
        color: {COLORS["text_primary"]};
    }}
    
    QMainWindow, QWidget {{
        background-color: {COLORS["bg_main"]};
    }}
    
    QLabel#headerLabel {{
        font-size: 20px;
        font-weight: bold;
        color: white;
        padding: 10px;
    }}
    
    QLabel#sectionTitle {{
        font-size: 16px;
        font-weight: bold;
        color: {COLORS["text_primary"]};
        padding: 8px 0;
    }}
    
    QLabel#subtitle {{
        font-size: 12px;
        color: {COLORS["text_secondary"]};
    }}
    
    QPushButton#navButton {{
        background-color: transparent;
        border: none;
        padding: 12px 20px;
        text-align: left;
        color: #ECF0F1;
        font-size: 14px;
        border-left: 3px solid transparent;
    }}
    
    QPushButton#navButton:hover {{
        background-color: #34495E;
        color: white;
    }}
    
    QPushButton#navButton:checked {{
        background-color: {COLORS["primary"]};
        color: white;
        border-left: 3px solid {COLORS["accent"]};
    }}
    
    QPushButton#primaryButton {{
        background-color: {COLORS["primary"]};
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 4px;
        font-size: 13px;
        font-weight: bold;
    }}
    
    QPushButton#primaryButton:hover {{
        background-color: #1976D2;
    }}
    
    QPushButton#primaryButton:disabled {{
        background-color: #BBDEFB;
    }}
    
    QPushButton#secondaryButton {{
        background-color: {COLORS["secondary"]};
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 4px;
        font-size: 13px;
        font-weight: bold;
    }}
    
    QPushButton#secondaryButton:hover {{
        background-color: #388E3C;
    }}
    
    QPushButton#dangerButton {{
        background-color: {COLORS["danger"]};
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 4px;
        font-size: 13px;
        font-weight: bold;
    }}
    
    QPushButton#dangerButton:hover {{
        background-color: #D32F2F;
    }}
    
    QPushButton#accentButton {{
        background-color: {COLORS["accent"]};
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 4px;
        font-size: 13px;
        font-weight: bold;
    }}
    
    QPushButton#accentButton:hover {{
        background-color: #F57C00;
    }}
    
    QLineEdit, QComboBox, QDateEdit, QDateTimeEdit, QSpinBox, QDoubleSpinBox {{
        background-color: white;
        border: 1px solid {COLORS["border"]};
        border-radius: 4px;
        padding: 6px 10px;
        font-size: 13px;
        min-height: 24px;
    }}
    
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QDateTimeEdit:focus {{
        border: 1px solid {COLORS["primary"]};
        outline: none;
    }}
    
    QTextEdit, QPlainTextEdit {{
        background-color: white;
        border: 1px solid {COLORS["border"]};
        border-radius: 4px;
        padding: 8px;
        font-size: 13px;
    }}
    
    QTextEdit:focus, QPlainTextEdit:focus {{
        border: 1px solid {COLORS["primary"]};
    }}
    
    QTableWidget, QTableView {{
        background-color: white;
        border: 1px solid {COLORS["border"]};
        border-radius: 4px;
        gridline-color: {COLORS["border"]};
        selection-background-color: #E3F2FD;
        selection-color: {COLORS["text_primary"]};
    }}
    
    QHeaderView::section {{
        background-color: #FAFAFA;
        border: none;
        border-bottom: 1px solid {COLORS["border"]};
        padding: 10px;
        font-weight: bold;
        font-size: 13px;
        color: {COLORS["text_primary"]};
    }}
    
    QTableWidget::item {{
        padding: 8px;
        border: none;
        border-bottom: 1px solid {COLORS["border"]};
    }}
    
    QTableWidget::item:alternate {{
        background-color: #FAFAFA;
    }}
    
    QTreeWidget {{
        background-color: white;
        border: 1px solid {COLORS["border"]};
        border-radius: 4px;
        padding: 4px;
    }}
    
    QTreeWidget::item {{
        padding: 6px 4px;
    }}
    
    QTreeWidget::item:selected {{
        background-color: #E3F2FD;
        color: {COLORS["text_primary"]};
    }}
    
    QGroupBox {{
        background-color: white;
        border: 1px solid {COLORS["border"]};
        border-radius: 8px;
        margin-top: 10px;
        padding: 12px;
        font-weight: bold;
        font-size: 14px;
    }}
    
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 12px;
        padding: 0 8px 0 8px;
        color: {COLORS["text_primary"]};
    }}
    
    QScrollBar:vertical {{
        background-color: #FAFAFA;
        width: 8px;
        margin: 0;
    }}
    
    QScrollBar::handle:vertical {{
        background-color: #BDBDBD;
        border-radius: 4px;
        min-height: 20px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background-color: {COLORS["primary"]};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    
    QScrollBar:horizontal {{
        background-color: #FAFAFA;
        height: 8px;
        margin: 0;
    }}
    
    QScrollBar::handle:horizontal {{
        background-color: #BDBDBD;
        border-radius: 4px;
        min-width: 20px;
    }}
    
    QScrollBar::handle:horizontal:hover {{
        background-color: {COLORS["primary"]};
    }}
    
    QTabWidget::pane {{
        border: 1px solid {COLORS["border"]};
        border-radius: 4px;
        top: -1px;
        background-color: white;
    }}
    
    QTabBar::tab {{
        background-color: #FAFAFA;
        border: 1px solid {COLORS["border"]};
        border-bottom: none;
        border-radius: 4px 4px 0 0;
        padding: 8px 20px;
        margin-right: 2px;
        font-size: 13px;
    }}
    
    QTabBar::tab:selected {{
        background-color: white;
        color: {COLORS["primary"]};
        border-bottom: 2px solid {COLORS["primary"]};
    }}
    
    QListWidget {{
        background-color: white;
        border: 1px solid {COLORS["border"]};
        border-radius: 4px;
        padding: 4px;
    }}
    
    QListWidget::item {{
        padding: 8px;
        border-radius: 4px;
    }}
    
    QListWidget::item:selected {{
        background-color: #E3F2FD;
        color: {COLORS["text_primary"]};
    }}
    
    QListWidget::item:hover {{
        background-color: #F5F5F5;
    }}
    
    QProgressBar {{
        border: none;
        border-radius: 4px;
        background-color: #E0E0E0;
        text-align: center;
        height: 8px;
    }}
    
    QProgressBar::chunk {{
        border-radius: 4px;
        background-color: {COLORS["secondary"]};
    }}
    
    QStatusBar {{
        background-color: white;
        border-top: 1px solid {COLORS["border"]};
        color: {COLORS["text_secondary"]};
        font-size: 12px;
    }}
    
    QMenu {{
        background-color: white;
        border: 1px solid {COLORS["border"]};
        border-radius: 4px;
        padding: 4px;
    }}
    
    QMenu::item {{
        padding: 8px 20px;
        border-radius: 4px;
    }}
    
    QMenu::item:selected {{
        background-color: {COLORS["primary"]};
        color: white;
    }}
"""

CARD_STYLE = f"""
    QFrame#card {{
        background-color: white;
        border-radius: 8px;
        border: 1px solid {COLORS["border"]};
    }}
    
    QFrame#card:hover {{
        border: 1px solid {COLORS["primary"]};
    }}
"""

SIDEBAR_STYLE = f"""
    QFrame#sidebar {{
        background-color: {COLORS["bg_sidebar"]};
    }}
    
    QFrame#sidebarHeader {{
        background-color: {COLORS["primary"]};
    }}
    
    QLabel#sidebarTitle {{
        color: white;
        font-size: 18px;
        font-weight: bold;
    }}
    
    QLabel#sidebarSubtitle {{
        color: #B0BEC5;
        font-size: 11px;
    }}
"""
