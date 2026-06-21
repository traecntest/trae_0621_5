from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QBrush
from config import COLORS
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
rcParams['axes.unicode_minus'] = False


class CircularProgressBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.score = 0
        self.status = ""
        self.setMinimumSize(180, 180)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_score(self, score, status):
        self.score = score
        self.status = status
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        width = self.width()
        height = self.height()
        size = min(width, height)
        margin = 20
        arc_size = size - margin * 2
        start_x = (width - arc_size) / 2
        start_y = (height - arc_size) / 2

        pen_width = 12
        background_pen = QPen(QColor(COLORS["border"]))
        background_pen.setWidth(pen_width)
        background_pen.setCapStyle(Qt.RoundCap)
        painter.setPen(background_pen)
        painter.drawArc(QRectF(start_x, start_y, arc_size, arc_size), 0, 360 * 16)

        if self.score >= 80:
            progress_color = QColor(COLORS["secondary"])
        elif self.score >= 60:
            progress_color = QColor(COLORS["accent"])
        else:
            progress_color = QColor(COLORS["danger"])

        progress_pen = QPen(progress_color)
        progress_pen.setWidth(pen_width)
        progress_pen.setCapStyle(Qt.RoundCap)
        painter.setPen(progress_pen)
        span_angle = int((self.score / 100) * 360 * 16)
        painter.drawArc(QRectF(start_x, start_y, arc_size, arc_size), 90 * 16, -span_angle)

        painter.setPen(QColor(COLORS["text_primary"]))
        score_font = QFont()
        score_font.setPointSize(32)
        score_font.setBold(True)
        painter.setFont(score_font)
        painter.drawText(QRectF(start_x, start_y, arc_size, arc_size), Qt.AlignCenter, f"{self.score}")

        painter.setPen(QColor(COLORS["text_secondary"]))
        status_font = QFont()
        status_font.setPointSize(12)
        painter.setFont(status_font)
        status_rect = QRectF(start_x, start_y + arc_size / 2 + 10, arc_size, 30)
        painter.drawText(status_rect, Qt.AlignCenter, self.status)


class DashboardPage(QWidget):
    member_clicked = Signal(int)
    report_clicked = Signal(int)
    add_member_clicked = Signal()
    import_report_clicked = Signal()
    add_reminder_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        main_layout = QGridLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        self._create_health_score_card()
        self._create_overview_card()
        self._create_abnormal_indicators_card()
        self._create_chart_card()
        self._create_quick_actions_card()

        main_layout.addWidget(self.health_score_card, 0, 0, 2, 1)
        main_layout.addWidget(self.overview_card, 0, 1, 1, 2)
        main_layout.addWidget(self.quick_actions_card, 1, 1, 1, 2)
        main_layout.addWidget(self.abnormal_indicators_card, 2, 0, 1, 2)
        main_layout.addWidget(self.chart_card, 2, 2, 1, 1)

        main_layout.setRowStretch(0, 1)
        main_layout.setRowStretch(1, 1)
        main_layout.setRowStretch(2, 2)
        main_layout.setColumnStretch(0, 1)
        main_layout.setColumnStretch(1, 1)
        main_layout.setColumnStretch(2, 1)

    def _create_health_score_card(self):
        self.health_score_card = QFrame()
        self.health_score_card.setObjectName("card")
        self.health_score_card.setStyleSheet(f"""
            QFrame#card {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QVBoxLayout(self.health_score_card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("健康评分")
        title.setObjectName("sectionTitle")
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(title)

        self.circular_progress = CircularProgressBar()
        layout.addWidget(self.circular_progress, 1, Qt.AlignCenter)

        tip_label = QLabel("基于最近30天健康数据分析")
        tip_label.setObjectName("subtitle")
        tip_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(tip_label)

    def _create_overview_card(self):
        self.overview_card = QFrame()
        self.overview_card.setObjectName("card")
        self.overview_card.setStyleSheet(f"""
            QFrame#card {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QVBoxLayout(self.overview_card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("健康概览")
        title.setObjectName("sectionTitle")
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(title)

        stats_layout = QGridLayout()
        stats_layout.setSpacing(16)

        self.member_count_label = self._create_stat_item("家庭成员", "0", COLORS["primary"], "👥")
        self.report_count_label = self._create_stat_item("报告数量", "0", COLORS["secondary"], "📄")
        self.abnormal_count_label = self._create_stat_item("异常指标", "0", COLORS["danger"], "⚠️")
        self.reminder_count_label = self._create_stat_item("即将到期", "0", COLORS["accent"], "🔔")

        stats_layout.addWidget(self.member_count_label, 0, 0)
        stats_layout.addWidget(self.report_count_label, 0, 1)
        stats_layout.addWidget(self.abnormal_count_label, 0, 2)
        stats_layout.addWidget(self.reminder_count_label, 0, 3)

        for i in range(4):
            stats_layout.setColumnStretch(i, 1)

        layout.addLayout(stats_layout)

    def _create_stat_item(self, title, value, color, icon):
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {color}15;
                border-radius: 8px;
                padding: 16px;
            }}
        """)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 24px;")
        layout.addWidget(icon_label)

        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {color};")
        layout.addWidget(value_label)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"font-size: 13px; color: {COLORS['text_secondary']};")
        layout.addWidget(title_label)

        frame.setProperty("value_label", value_label)
        return frame

    def _create_abnormal_indicators_card(self):
        self.abnormal_indicators_card = QFrame()
        self.abnormal_indicators_card.setObjectName("card")
        self.abnormal_indicators_card.setStyleSheet(f"""
            QFrame#card {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QVBoxLayout(self.abnormal_indicators_card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("最新异常指标")
        title.setObjectName("sectionTitle")
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(title)

        self.abnormal_table = QTableWidget()
        self.abnormal_table.setColumnCount(5)
        self.abnormal_table.setHorizontalHeaderLabels(["成员", "指标名称", "检测值", "参考范围", "检测日期"])
        self.abnormal_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.abnormal_table.verticalHeader().setVisible(False)
        self.abnormal_table.setAlternatingRowColors(True)
        self.abnormal_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.abnormal_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.abnormal_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: white;
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                gridline-color: {COLORS["border"]};
            }}
            QHeaderView::section {{
                background-color: #FAFAFA;
                border: none;
                border-bottom: 1px solid {COLORS["border"]};
                padding: 12px;
                font-weight: bold;
                font-size: 13px;
            }}
            QTableWidget::item {{
                padding: 10px;
                border: none;
                border-bottom: 1px solid {COLORS["border"]};
            }}
            QTableWidget::item:alternate {{
                background-color: #FAFAFA;
            }}
        """)
        layout.addWidget(self.abnormal_table)

    def _create_chart_card(self):
        self.chart_card = QFrame()
        self.chart_card.setObjectName("card")
        self.chart_card.setStyleSheet(f"""
            QFrame#card {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QVBoxLayout(self.chart_card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("近期健康趋势")
        title.setObjectName("sectionTitle")
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['text_primary']};")
        title.setMinimumHeight(28)
        layout.addWidget(title)

        self.figure = Figure(figsize=(7, 5), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color: white;")
        self.canvas.setMinimumHeight(400)
        layout.addWidget(self.canvas, 1)

        self._init_chart()

    def _init_chart(self):
        self.figure.clear()

        gs = self.figure.add_gridspec(2, 1, hspace=0.4, top=0.92, bottom=0.12, left=0.12, right=0.95)
        ax1 = self.figure.add_subplot(gs[0])
        ax2 = self.figure.add_subplot(gs[1])

        ax1.set_title("血压趋势", fontsize=12, fontweight='bold', color=COLORS["text_primary"], pad=12)
        ax1.set_ylabel("mmHg", fontsize=10, color=COLORS["text_secondary"], labelpad=8)
        ax1.tick_params(colors=COLORS["text_secondary"], labelsize=9, pad=6)
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        ax1.spines['left'].set_color(COLORS["border"])
        ax1.spines['bottom'].set_color(COLORS["border"])
        ax1.grid(True, linestyle='--', alpha=0.3, color=COLORS["border"])

        ax2.set_title("血糖趋势", fontsize=12, fontweight='bold', color=COLORS["text_primary"], pad=12)
        ax2.set_xlabel("日期", fontsize=10, color=COLORS["text_secondary"], labelpad=8)
        ax2.set_ylabel("mmol/L", fontsize=10, color=COLORS["text_secondary"], labelpad=8)
        ax2.tick_params(colors=COLORS["text_secondary"], labelsize=9, pad=6)
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        ax2.spines['left'].set_color(COLORS["border"])
        ax2.spines['bottom'].set_color(COLORS["border"])
        ax2.grid(True, linestyle='--', alpha=0.3, color=COLORS["border"])

        self.canvas.draw()

    def _create_quick_actions_card(self):
        self.quick_actions_card = QFrame()
        self.quick_actions_card.setObjectName("card")
        self.quick_actions_card.setStyleSheet(f"""
            QFrame#card {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QVBoxLayout(self.quick_actions_card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("快速操作")
        title.setObjectName("sectionTitle")
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(title)

        actions_layout = QGridLayout()
        actions_layout.setSpacing(16)

        self.add_member_btn = self._create_action_button("添加成员", "👤", COLORS["primary"])
        self.import_report_btn = self._create_action_button("导入报告", "📥", COLORS["secondary"])
        self.add_reminder_btn = self._create_action_button("添加提醒", "⏰", COLORS["accent"])
        self.view_report_btn = self._create_action_button("查看报告", "📊", COLORS["primary"])

        self.add_member_btn.clicked.connect(self.add_member_clicked.emit)
        self.import_report_btn.clicked.connect(self.import_report_clicked.emit)
        self.add_reminder_btn.clicked.connect(self.add_reminder_clicked.emit)

        actions_layout.addWidget(self.add_member_btn, 0, 0)
        actions_layout.addWidget(self.import_report_btn, 0, 1)
        actions_layout.addWidget(self.add_reminder_btn, 1, 0)
        actions_layout.addWidget(self.view_report_btn, 1, 1)

        actions_layout.setColumnStretch(0, 1)
        actions_layout.setColumnStretch(1, 1)
        actions_layout.setRowStretch(0, 1)
        actions_layout.setRowStretch(1, 1)

        layout.addLayout(actions_layout, 1)

    def _create_action_button(self, text, icon, color):
        btn = QPushButton()
        btn.setMinimumHeight(120)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color}10;
                border: 2px solid transparent;
                border-radius: 12px;
                padding: 15px;
                text-align: center;
            }}
            QPushButton:hover {{
                background-color: {color}20;
                border: 2px solid {color};
            }}
            QPushButton:pressed {{
                background-color: {color}30;
            }}
        """)

        btn_layout = QVBoxLayout(btn)
        btn_layout.setContentsMargins(20, 18, 20, 18)
        btn_layout.setSpacing(10)

        icon_label = QLabel(icon)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 32px;")
        icon_label.setMinimumHeight(40)
        btn_layout.addWidget(icon_label)

        text_label = QLabel(text)
        text_label.setAlignment(Qt.AlignCenter)
        text_label.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {color};")
        text_label.setMinimumHeight(24)
        text_label.setWordWrap(True)
        btn_layout.addWidget(text_label)

        btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        return btn

    def set_health_score(self, score, status):
        self.circular_progress.set_score(score, status)

    def set_overview_stats(self, stats_dict):
        if "member_count" in stats_dict:
            self.member_count_label.property("value_label").setText(str(stats_dict["member_count"]))
        if "report_count" in stats_dict:
            self.report_count_label.property("value_label").setText(str(stats_dict["report_count"]))
        if "abnormal_count" in stats_dict:
            self.abnormal_count_label.property("value_label").setText(str(stats_dict["abnormal_count"]))
        if "reminder_count" in stats_dict:
            self.reminder_count_label.property("value_label").setText(str(stats_dict["reminder_count"]))

    def set_abnormal_indicators(self, indicators_list):
        self.abnormal_table.setRowCount(len(indicators_list))
        for row, indicator in enumerate(indicators_list):
            member_name = indicator.get("member_name", "")
            name = indicator.get("name", "")
            value = indicator.get("value", "")
            ref_range = indicator.get("ref_range", "")
            date = indicator.get("date", "")

            member_item = QTableWidgetItem(member_name)
            name_item = QTableWidgetItem(name)
            value_item = QTableWidgetItem(str(value))
            ref_item = QTableWidgetItem(ref_range)
            date_item = QTableWidgetItem(date)

            value_item.setForeground(QBrush(QColor(COLORS["danger"])))
            value_item.setFont(QFont("", -1, QFont.Bold))

            self.abnormal_table.setItem(row, 0, member_item)
            self.abnormal_table.setItem(row, 1, name_item)
            self.abnormal_table.setItem(row, 2, value_item)
            self.abnormal_table.setItem(row, 3, ref_item)
            self.abnormal_table.setItem(row, 4, date_item)

    def update_charts(self, indicators_data):
        self.figure.clear()

        gs = self.figure.add_gridspec(2, 1, hspace=0.4, top=0.92, bottom=0.12, left=0.12, right=0.95)
        ax1 = self.figure.add_subplot(gs[0])
        ax2 = self.figure.add_subplot(gs[1])

        dates = indicators_data.get("dates", [])
        sbp_data = indicators_data.get("sbp", [])
        dbp_data = indicators_data.get("dbp", [])
        glucose_data = indicators_data.get("glucose", [])

        ax1.set_title("血压趋势", fontsize=12, fontweight='bold', color=COLORS["text_primary"], pad=12)
        ax1.set_ylabel("mmHg", fontsize=10, color=COLORS["text_secondary"], labelpad=8)
        ax1.tick_params(colors=COLORS["text_secondary"], labelsize=9, pad=6)
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        ax1.spines['left'].set_color(COLORS["border"])
        ax1.spines['bottom'].set_color(COLORS["border"])
        ax1.grid(True, linestyle='--', alpha=0.3, color=COLORS["border"])

        if dates and sbp_data:
            ax1.plot(dates, sbp_data, color=COLORS["primary"], marker='o', markersize=4,
                     linewidth=2, label='收缩压')
        if dates and dbp_data:
            ax1.plot(dates, dbp_data, color=COLORS["secondary"], marker='s', markersize=4,
                     linewidth=2, label='舒张压')

        if len(dates) > 6:
            ax1.set_xticks(dates[::len(dates) // 6])
        ax1.tick_params(axis='x', rotation=30)
        ax1.legend(fontsize=9, loc='best', framealpha=0.9)

        ax2.set_title("血糖趋势", fontsize=12, fontweight='bold', color=COLORS["text_primary"], pad=12)
        ax2.set_xlabel("日期", fontsize=10, color=COLORS["text_secondary"], labelpad=8)
        ax2.set_ylabel("mmol/L", fontsize=10, color=COLORS["text_secondary"], labelpad=8)
        ax2.tick_params(colors=COLORS["text_secondary"], labelsize=9, pad=6)
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        ax2.spines['left'].set_color(COLORS["border"])
        ax2.spines['bottom'].set_color(COLORS["border"])
        ax2.grid(True, linestyle='--', alpha=0.3, color=COLORS["border"])

        if dates and glucose_data:
            ax2.plot(dates, glucose_data, color=COLORS["accent"], marker='^', markersize=4,
                     linewidth=2, label='血糖')

        if len(dates) > 6:
            ax2.set_xticks(dates[::len(dates) // 6])
        ax2.tick_params(axis='x', rotation=30)
        ax2.legend(fontsize=9, loc='best', framealpha=0.9)

        self.canvas.draw()
