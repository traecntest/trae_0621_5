from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QStackedWidget, QLabel, QLineEdit, QComboBox, QListWidget,
    QListWidgetItem, QStatusBar, QFrame, QButtonGroup, QSizePolicy,
    QScrollArea, QAbstractScrollArea
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QIcon

from config import WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE, COLORS
from .styles import GLOBAL_STYLE, SIDEBAR_STYLE, CARD_STYLE
from .dashboard_page import DashboardPage
from .archives_page import ArchivesPage
from .analysis_page import AnalysisPage
from .reminder_page import ReminderPage


class MainWindow(QMainWindow):
    current_member_changed = Signal(int)
    page_changed = Signal(int)
    search_triggered = Signal(str)
    file_dropped = Signal(list)
    add_member_requested = Signal()
    add_reminder_requested = Signal()
    import_report_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setAcceptDrops(True)
        self.setStyleSheet(GLOBAL_STYLE)
        self._center_window()
        self._init_ui()

    def _center_window(self):
        screen = self.screen()
        if screen:
            screen_geometry = screen.availableGeometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self._create_sidebar(main_layout)
        self._create_content_area(main_layout)
        self._create_right_panel(main_layout)
        self._create_status_bar()
        self._connect_button_signals()

    def _create_sidebar(self, parent_layout):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setStyleSheet(SIDEBAR_STYLE)
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        sidebar_header = QFrame()
        sidebar_header.setObjectName("sidebarHeader")
        header_layout = QVBoxLayout(sidebar_header)
        header_layout.setContentsMargins(20, 20, 20, 20)

        title_label = QLabel("颐康管家")
        title_label.setObjectName("sidebarTitle")
        subtitle_label = QLabel("家庭健康管理系统")
        subtitle_label.setObjectName("sidebarSubtitle")

        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        sidebar_layout.addWidget(sidebar_header)

        nav_layout = QVBoxLayout()
        nav_layout.setContentsMargins(0, 10, 0, 10)
        nav_layout.setSpacing(5)

        self.nav_button_group = QButtonGroup(self)
        self.nav_button_group.setExclusive(True)

        nav_items = [
            ("仪表盘", 0),
            ("档案中心", 1),
            ("数据分析", 2),
            ("提醒设置", 3)
        ]

        self.nav_buttons = []
        for text, index in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.setMinimumHeight(45)
            self.nav_button_group.addButton(btn, index)
            self.nav_buttons.append(btn)
            nav_layout.addWidget(btn)

        self.nav_buttons[0].setChecked(True)
        self.nav_button_group.idClicked.connect(self._on_nav_clicked)

        nav_layout.addStretch()
        sidebar_layout.addLayout(nav_layout)
        parent_layout.addWidget(sidebar)

    def _create_content_area(self, parent_layout):
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self._create_top_bar(content_layout)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet(CARD_STYLE)

        self.dashboard_page = DashboardPage()
        self.archives_page = ArchivesPage()
        self.analysis_page = AnalysisPage()
        self.reminder_page = ReminderPage()

        self.stacked_widget.addWidget(self._wrap_with_scroll_area(self.dashboard_page))
        self.stacked_widget.addWidget(self._wrap_with_scroll_area(self.archives_page))
        self.stacked_widget.addWidget(self._wrap_with_scroll_area(self.analysis_page))
        self.stacked_widget.addWidget(self._wrap_with_scroll_area(self.reminder_page))

        content_layout.addWidget(self.stacked_widget, 1)

        content_container = QWidget()
        content_container.setLayout(content_layout)
        content_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        parent_layout.addWidget(content_container, 1)

    def _wrap_with_scroll_area(self, widget):
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setWidget(widget)
        widget.setMinimumSize(widget.sizeHint())
        return scroll_area

    def _create_top_bar(self, parent_layout):
        top_bar = QFrame()
        top_bar.setStyleSheet(CARD_STYLE)
        top_bar.setFixedHeight(60)
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 0, 20, 0)
        top_layout.setSpacing(15)

        title_label = QLabel("颐康管家")
        title_label.setObjectName("headerLabel")
        title_label.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['text_primary']};")

        member_label = QLabel("当前成员：")
        member_label.setStyleSheet(f"color: {COLORS['text_secondary']};")

        self.member_combo = QComboBox()
        self.member_combo.addItem("张大爷", 1)
        self.member_combo.addItem("李奶奶", 2)
        self.member_combo.addItem("张小军", 3)
        self.member_combo.addItem("王小花", 4)
        self.member_combo.setFixedWidth(150)
        self.member_combo.currentIndexChanged.connect(self._on_member_changed)

        top_layout.addWidget(title_label)
        top_layout.addSpacing(30)
        top_layout.addWidget(member_label)
        top_layout.addWidget(self.member_combo)
        top_layout.addStretch()

        parent_layout.addWidget(top_bar)

    def _create_right_panel(self, parent_layout):
        right_panel = QFrame()
        right_panel.setStyleSheet(CARD_STYLE)
        right_panel.setFixedWidth(280)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(15, 15, 15, 15)
        right_layout.setSpacing(15)

        search_label = QLabel("搜索")
        search_label.setObjectName("sectionTitle")
        right_layout.addWidget(search_label)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索档案、提醒...")
        self.search_input.returnPressed.connect(self._on_search)
        right_layout.addWidget(self.search_input)

        search_btn = QPushButton("搜索")
        search_btn.setObjectName("primaryButton")
        search_btn.clicked.connect(self._on_search)
        right_layout.addWidget(search_btn)

        quick_add_label = QLabel("快速操作")
        quick_add_label.setObjectName("sectionTitle")
        right_layout.addWidget(quick_add_label)

        self.add_archive_btn = QPushButton("+ 添加档案")
        self.add_archive_btn.setObjectName("secondaryButton")
        self.add_archive_btn.setMinimumHeight(42)
        right_layout.addWidget(self.add_archive_btn)

        self.add_reminder_btn = QPushButton("+ 添加提醒")
        self.add_reminder_btn.setObjectName("accentButton")
        self.add_reminder_btn.setMinimumHeight(42)
        right_layout.addWidget(self.add_reminder_btn)

        self.import_btn = QPushButton("📁 导入体检报告")
        self.import_btn.setObjectName("primaryButton")
        self.import_btn.setMinimumHeight(42)
        self.import_btn.setToolTip("也可以拖放图片或PDF文件到窗口")
        right_layout.addWidget(self.import_btn)

        recent_label = QLabel("近期提醒")
        recent_label.setObjectName("sectionTitle")
        right_layout.addWidget(recent_label)

        self.reminder_list = QListWidget()
        self._populate_reminders()
        right_layout.addWidget(self.reminder_list, 1)

        drop_hint = QLabel("💡 拖放图片/PDF到窗口\n可快速导入体检报告")
        drop_hint.setAlignment(Qt.AlignCenter)
        drop_hint.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; padding: 10px;")
        right_layout.addWidget(drop_hint)

        parent_layout.addWidget(right_panel)

    def _populate_reminders(self):
        reminders = [
            ("今天 08:00", "张大爷 - 服用降压药"),
            ("今天 14:00", "李奶奶 - 测量血糖"),
            ("明天 09:00", "张大爷 - 医院复诊"),
            ("后天 10:00", "张小军 - 疫苗接种"),
            ("06-25 08:30", "王小花 - 年度体检")
        ]
        for time, content in reminders:
            item = QListWidgetItem()
            widget = QWidget()
            layout = QVBoxLayout(widget)
            layout.setContentsMargins(8, 8, 8, 8)
            layout.setSpacing(2)

            time_label = QLabel(time)
            time_label.setStyleSheet(f"font-size: 11px; color: {COLORS['primary']}; font-weight: bold;")

            content_label = QLabel(content)
            content_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_primary']};")
            content_label.setWordWrap(True)

            layout.addWidget(time_label)
            layout.addWidget(content_label)

            item.setSizeHint(widget.sizeHint())
            self.reminder_list.addItem(item)
            self.reminder_list.setItemWidget(item, widget)

    def _create_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        version_label = QLabel("版本: v1.0.0")
        version_label.setStyleSheet(f"color: {COLORS['text_secondary']};")

        self.db_status_label = QLabel("● 数据库: 已连接")
        self.db_status_label.setStyleSheet(f"color: {COLORS['secondary']};")

        self.status_bar.addPermanentWidget(version_label)
        self.status_bar.addPermanentWidget(self.db_status_label)
        self.status_bar.showMessage("就绪", 5000)

    def _on_nav_clicked(self, index):
        self.stacked_widget.setCurrentIndex(index)
        self.page_changed.emit(index)

    def _on_member_changed(self, index):
        member_id = self.member_combo.currentData()
        self.current_member_changed.emit(member_id)

    def _on_search(self):
        keyword = self.search_input.text().strip()
        if keyword:
            self.search_triggered.emit(keyword)
            self.status_bar.showMessage(f"搜索: {keyword}", 3000)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            supported_extensions = ('.pdf', '.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff')
            for url in event.mimeData().urls():
                if url.toLocalFile().lower().endswith(supported_extensions):
                    event.acceptProposedAction()
                    self.status_bar.showMessage("释放以导入体检报告", 1000)
                    return
        event.ignore()

    def dropEvent(self, event: QDropEvent):
        file_paths = []
        supported_extensions = ('.pdf', '.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff')
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path.lower().endswith(supported_extensions):
                file_paths.append(file_path)

        if file_paths:
            event.acceptProposedAction()
            self.file_dropped.emit(file_paths)
            self.status_bar.showMessage(f"已导入 {len(file_paths)} 个文件", 5000)
        else:
            event.ignore()

    def set_current_page(self, index):
        if 0 <= index < 4:
            self.nav_buttons[index].setChecked(True)
            self.stacked_widget.setCurrentIndex(index)

    def set_current_member(self, member_id):
        index = self.member_combo.findData(member_id)
        if index >= 0:
            self.member_combo.setCurrentIndex(index)

    def update_members(self, members):
        self.member_combo.clear()
        for name, member_id in members:
            self.member_combo.addItem(name, member_id)

    def _connect_button_signals(self):
        self.add_archive_btn.clicked.connect(self._on_add_archive)
        self.add_reminder_btn.clicked.connect(self._on_add_reminder)
        self.import_btn.clicked.connect(self._on_import_report)

    def _on_add_archive(self):
        self.add_member_requested.emit()
        self.page_changed.emit(1)
        self.set_current_page(1)
        self.status_bar.showMessage("添加档案", 3000)

    def _on_add_reminder(self):
        self.add_reminder_requested.emit()
        self.page_changed.emit(3)
        self.set_current_page(3)
        self.status_bar.showMessage("添加提醒", 3000)

    def _on_import_report(self):
        self.import_report_requested.emit()
        self.status_bar.showMessage("请拖放报告文件到窗口，或在档案中心导入", 5000)

    def set_db_status(self, connected):
        if connected:
            self.db_status_label.setText("● 数据库: 已连接")
            self.db_status_label.setStyleSheet(f"color: {COLORS['secondary']};")
        else:
            self.db_status_label.setText("● 数据库: 未连接")
            self.db_status_label.setStyleSheet(f"color: {COLORS['danger']};")

    def add_reminder(self, time_str, content):
        item = QListWidgetItem()
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(2)

        time_label = QLabel(time_str)
        time_label.setStyleSheet(f"font-size: 11px; color: {COLORS['primary']}; font-weight: bold;")

        content_label = QLabel(content)
        content_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_primary']};")
        content_label.setWordWrap(True)

        layout.addWidget(time_label)
        layout.addWidget(content_label)

        item.setSizeHint(widget.sizeHint())
        self.reminder_list.insertItem(0, item)
        self.reminder_list.setItemWidget(item, widget)


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
