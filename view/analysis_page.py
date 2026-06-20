from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QLabel,
    QPushButton, QComboBox, QListWidget, QListWidgetItem, QSplitter,
    QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QBrush
from config import COLORS, MEDICAL_INDICATORS
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
rcParams['axes.unicode_minus'] = False


class AnalysisPage(QWidget):
    member_changed = Signal(int)
    category_changed = Signal(str)
    indicators_selected = Signal(list)
    date_range_changed = Signal(str)
    export_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        self._create_top_bar()
        main_layout.addWidget(self.top_bar)

        self._create_main_content()
        main_layout.addWidget(self.main_splitter, 1)

        self._create_trend_analysis_area()
        main_layout.addWidget(self.trend_analysis_area)

    def _create_top_bar(self):
        self.top_bar = QFrame()
        self.top_bar.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QHBoxLayout(self.top_bar)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)

        member_label = QLabel("成员：")
        member_label.setStyleSheet(f"font-size: 14px; color: {COLORS['text_primary']};")
        self.member_combo = QComboBox()
        self.member_combo.setStyleSheet(f"""
            QComboBox {{
                padding: 8px 16px;
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                background-color: white;
                min-width: 120px;
                font-size: 14px;
            }}
            QComboBox:hover {{
                border-color: {COLORS["primary"]};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
        """)
        layout.addWidget(member_label)
        layout.addWidget(self.member_combo)

        category_label = QLabel("指标类别：")
        category_label.setStyleSheet(f"font-size: 14px; color: {COLORS['text_primary']};")
        self.category_combo = QComboBox()
        self.category_combo.addItems(["血常规", "尿常规", "生化检验", "生命体征"])
        self.category_combo.setStyleSheet(f"""
            QComboBox {{
                padding: 8px 16px;
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                background-color: white;
                min-width: 120px;
                font-size: 14px;
            }}
            QComboBox:hover {{
                border-color: {COLORS["primary"]};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
        """)
        layout.addWidget(category_label)
        layout.addWidget(self.category_combo)

        date_label = QLabel("时间范围：")
        date_label.setStyleSheet(f"font-size: 14px; color: {COLORS['text_primary']};")
        self.date_combo = QComboBox()
        self.date_combo.addItems(["最近1个月", "最近3个月", "最近6个月", "最近1年", "全部"])
        self.date_combo.setStyleSheet(f"""
            QComboBox {{
                padding: 8px 16px;
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                background-color: white;
                min-width: 120px;
                font-size: 14px;
            }}
            QComboBox:hover {{
                border-color: {COLORS["primary"]};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
        """)
        layout.addWidget(date_label)
        layout.addWidget(self.date_combo)

        layout.addStretch(1)

        self.export_btn = QPushButton("导出图表")
        self.export_btn.setStyleSheet(f"""
            QPushButton {{
                padding: 8px 24px;
                background-color: {COLORS["primary"]};
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #1976D2;
            }}
            QPushButton:pressed {{
                background-color: #1565C0;
            }}
        """)
        layout.addWidget(self.export_btn)

    def _create_main_content(self):
        self.main_splitter = QSplitter(Qt.Horizontal)
        self.main_splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background-color: {COLORS["border"]};
                width: 2px;
            }}
        """)

        self._create_indicator_list()
        self.main_splitter.addWidget(self.indicator_list_frame)

        self._create_chart_area()
        self.main_splitter.addWidget(self.chart_frame)

        self.main_splitter.setSizes([250, 750])

    def _create_indicator_list(self):
        self.indicator_list_frame = QFrame()
        self.indicator_list_frame.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QVBoxLayout(self.indicator_list_frame)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("指标列表")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(title)

        tip_label = QLabel("可多选进行对比分析")
        tip_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']};")
        layout.addWidget(tip_label)

        self.indicator_list = QListWidget()
        self.indicator_list.setSelectionMode(QListWidget.MultiSelection)
        self.indicator_list.setStyleSheet(f"""
            QListWidget {{
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                background-color: white;
                font-size: 14px;
            }}
            QListWidget::item {{
                padding: 10px 12px;
                border-bottom: 1px solid {COLORS["border"]};
            }}
            QListWidget::item:last {{
                border-bottom: none;
            }}
            QListWidget::item:selected {{
                background-color: {COLORS["primary"]}20;
                color: {COLORS["primary"]};
            }}
            QListWidget::item:hover {{
                background-color: {COLORS["bg_main"]};
            }}
        """)
        layout.addWidget(self.indicator_list, 1)

    def _create_chart_area(self):
        self.chart_frame = QFrame()
        self.chart_frame.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)

        layout = QVBoxLayout(self.chart_frame)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("趋势图表")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(title)

        self.figure = Figure(figsize=(8, 5), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color: white;")
        self.toolbar = NavigationToolbar(self.canvas, self)
        self.toolbar.setStyleSheet(f"""
            QToolBar {{
                background-color: transparent;
                border: none;
                spacing: 4px;
            }}
            QToolButton {{
                background-color: {COLORS["bg_main"]};
                border: 1px solid {COLORS["border"]};
                border-radius: 4px;
                padding: 4px 8px;
                margin: 2px;
            }}
            QToolButton:hover {{
                background-color: {COLORS["primary"]}20;
                border-color: {COLORS["primary"]};
            }}
        """)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas, 1)

        self._init_empty_chart()

    def _init_empty_chart(self):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_title("请选择成员和指标查看趋势", fontsize=14, fontweight='bold', color=COLORS["text_secondary"])
        ax.set_facecolor('white')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color(COLORS["border"])
        ax.spines['bottom'].set_color(COLORS["border"])
        ax.tick_params(colors=COLORS["text_secondary"], labelsize=10)
        ax.grid(True, linestyle='--', alpha=0.3, color=COLORS["border"])
        self.figure.tight_layout(pad=2.0)
        self.canvas.draw()

    def _create_trend_analysis_area(self):
        self.trend_analysis_area = QFrame()
        self.trend_analysis_area.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)
        self.trend_analysis_area.setMinimumHeight(200)

        layout = QVBoxLayout(self.trend_analysis_area)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("趋势分析结果")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(title)

        self.cards_scroll = QScrollArea()
        self.cards_scroll.setWidgetResizable(True)
        self.cards_scroll.setFrameShape(QFrame.NoFrame)
        self.cards_scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {COLORS["bg_main"]};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {COLORS["border"]};
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {COLORS["text_secondary"]};
            }}
        """)

        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(12)
        self.cards_scroll.setWidget(self.cards_container)

        layout.addWidget(self.cards_scroll, 1)

        self._show_empty_analysis()

    def _show_empty_analysis(self):
        for i in reversed(range(self.cards_layout.count())):
            widget = self.cards_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        empty_label = QLabel("请选择成员和指标查看趋势分析结果")
        empty_label.setAlignment(Qt.AlignCenter)
        empty_label.setStyleSheet(f"font-size: 14px; color: {COLORS['text_secondary']}; padding: 40px;")
        self.cards_layout.addWidget(empty_label, 0, 0, 1, 4)

    def _connect_signals(self):
        self.member_combo.currentIndexChanged.connect(self._on_member_changed)
        self.category_combo.currentIndexChanged.connect(self._on_category_changed)
        self.indicator_list.itemSelectionChanged.connect(self._on_indicators_selected)
        self.date_combo.currentIndexChanged.connect(self._on_date_range_changed)
        self.export_btn.clicked.connect(self.export_clicked.emit)

    def _on_member_changed(self, index):
        if index >= 0:
            member_id = self.member_combo.itemData(index)
            self.member_changed.emit(member_id)

    def _on_category_changed(self, index):
        category_map = {
            0: "blood_routine",
            1: "urine_routine",
            2: "blood_chemistry",
            3: "vital_signs"
        }
        category_key = category_map.get(index, "blood_routine")
        self.category_changed.emit(category_key)
        self._update_indicator_list(category_key)

    def _update_indicator_list(self, category_key):
        self.indicator_list.clear()
        indicators = MEDICAL_INDICATORS.get(category_key, [])
        for indicator in indicators:
            item = QListWidgetItem(indicator["name"])
            item.setData(Qt.UserRole, indicator)
            self.indicator_list.addItem(item)

    def _on_indicators_selected(self):
        selected_items = self.indicator_list.selectedItems()
        selected_indicators = []
        for item in selected_items:
            indicator_data = item.data(Qt.UserRole)
            if indicator_data:
                selected_indicators.append(indicator_data)
        self.indicators_selected.emit(selected_indicators)

    def _on_date_range_changed(self, index):
        range_map = {
            0: "1m",
            1: "3m",
            2: "6m",
            3: "1y",
            4: "all"
        }
        range_key = range_map.get(index, "3m")
        self.date_range_changed.emit(range_key)

    def set_members(self, members_list):
        self.member_combo.clear()
        for member in members_list:
            member_id = member.get("id")
            member_name = member.get("name", "")
            self.member_combo.addItem(member_name, member_id)

    def set_indicators(self, indicators_list):
        self.indicator_list.clear()
        for indicator in indicators_list:
            item = QListWidgetItem(indicator.get("name", ""))
            item.setData(Qt.UserRole, indicator)
            self.indicator_list.addItem(item)

    def update_chart(self, chart_data):
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        ax.set_title("健康指标趋势对比", fontsize=14, fontweight='bold', color=COLORS["text_primary"])
        ax.set_xlabel("日期", fontsize=12, color=COLORS["text_secondary"])
        ax.set_ylabel("检测值", fontsize=12, color=COLORS["text_secondary"])
        ax.tick_params(colors=COLORS["text_secondary"], labelsize=10)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color(COLORS["border"])
        ax.spines['bottom'].set_color(COLORS["border"])
        ax.grid(True, linestyle='--', alpha=0.3, color=COLORS["border"])

        colors = [COLORS["primary"], COLORS["secondary"], COLORS["accent"], COLORS["danger"],
                  "#9C27B0", "#00BCD4", "#FF5722", "#795548"]

        dates = chart_data.get("dates", [])
        indicators_data = chart_data.get("indicators", {})

        for idx, (indicator_name, values) in enumerate(indicators_data.items()):
            color = colors[idx % len(colors)]
            if dates and values:
                ax.plot(dates, values, color=color, marker='o', markersize=4,
                        linewidth=2, label=indicator_name)

        if len(dates) > 8:
            step = max(1, len(dates) // 8)
            ax.set_xticks(dates[::step])
        ax.tick_params(axis='x', rotation=30)

        if indicators_data:
            ax.legend(fontsize=10, loc='best', framealpha=0.9)

        self.figure.tight_layout(pad=2.0)
        self.canvas.draw()

    def set_trend_analysis(self, analysis_results):
        for i in reversed(range(self.cards_layout.count())):
            widget = self.cards_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        if not analysis_results:
            self._show_empty_analysis()
            return

        for idx, result in enumerate(analysis_results):
            card = self._create_trend_card(result)
            row = idx // 4
            col = idx % 4
            self.cards_layout.addWidget(card, row, col)

        for col in range(4):
            self.cards_layout.setColumnStretch(col, 1)

    def _create_trend_card(self, result):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["bg_main"]};
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
        """)
        card.setMinimumHeight(140)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        name = result.get("name", "")
        current_value = result.get("current_value", "")
        unit = result.get("unit", "")
        ref_range = result.get("ref_range", "")
        trend = result.get("trend", "stable")
        is_abnormal = result.get("is_abnormal", False)
        health_score = result.get("health_score", 0)

        name_label = QLabel(name)
        name_label.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(name_label)

        value_row = QHBoxLayout()
        value_row.setSpacing(8)

        value_label = QLabel(f"{current_value} {unit}")
        value_style = f"font-size: 20px; font-weight: bold;"
        if is_abnormal:
            value_style += f" color: {COLORS['danger']};"
        else:
            value_style += f" color: {COLORS['secondary']};"
        value_label.setStyleSheet(value_style)
        value_row.addWidget(value_label)

        trend_icon = self._get_trend_icon(trend)
        trend_label = QLabel(trend_icon)
        trend_label.setStyleSheet("font-size: 20px;")
        value_row.addWidget(trend_label)

        value_row.addStretch(1)

        status_text = "异常" if is_abnormal else "正常"
        status_color = COLORS["danger"] if is_abnormal else COLORS["secondary"]
        status_label = QLabel(status_text)
        status_label.setStyleSheet(f"""
            QLabel {{
                padding: 4px 12px;
                background-color: {status_color}20;
                color: {status_color};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
        """)
        value_row.addWidget(status_label)

        layout.addLayout(value_row)

        ref_label = QLabel(f"参考范围：{ref_range}")
        ref_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']};")
        layout.addWidget(ref_label)

        score_row = QHBoxLayout()
        score_row.setSpacing(8)

        score_label = QLabel("健康评分：")
        score_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']};")
        score_row.addWidget(score_label)

        score_value_label = QLabel(f"{health_score}分")
        score_color = self._get_score_color(health_score)
        score_value_label.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {score_color};")
        score_row.addWidget(score_value_label)

        score_row.addStretch(1)

        trend_text = self._get_trend_text(trend)
        trend_text_label = QLabel(trend_text)
        trend_color = self._get_trend_color(trend)
        trend_text_label.setStyleSheet(f"font-size: 12px; color: {trend_color};")
        score_row.addWidget(trend_text_label)

        layout.addLayout(score_row)

        return card

    def _get_trend_icon(self, trend):
        icons = {
            "up": "📈",
            "down": "📉",
            "stable": "➡️"
        }
        return icons.get(trend, "➡️")

    def _get_trend_text(self, trend):
        texts = {
            "up": "上升趋势",
            "down": "下降趋势",
            "stable": "趋势稳定"
        }
        return texts.get(trend, "趋势稳定")

    def _get_trend_color(self, trend):
        colors = {
            "up": COLORS["danger"],
            "down": COLORS["accent"],
            "stable": COLORS["secondary"]
        }
        return colors.get(trend, COLORS["text_secondary"])

    def _get_score_color(self, score):
        if score >= 80:
            return COLORS["secondary"]
        elif score >= 60:
            return COLORS["accent"]
        else:
            return COLORS["danger"]
