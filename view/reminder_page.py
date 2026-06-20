from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QLabel, QFormLayout, QGroupBox, QTextEdit, QMessageBox,
    QComboBox, QDateTimeEdit, QButtonGroup, QRadioButton, QHeaderView, QAbstractItemView,
    QFrame, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QDateTime
from PySide6.QtGui import QColor, QBrush, QFont
from config import COLORS, REMINDER_TYPES


class ReminderPage(QWidget):
    add_reminder = Signal(dict)
    update_reminder = Signal(int, dict)
    delete_reminder = Signal(int)
    mark_completed = Signal(int)
    test_notification = Signal(str)
    filter_changed = Signal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_reminder = None
        self.reminders = []
        self.members = []
        self.current_type_filter = "all"
        self.current_status_filter = "all"
        self._init_ui()

    def _init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        main_layout.addWidget(splitter)

        self._init_filter_panel(splitter)
        self._init_table_panel(splitter)
        self._init_form_panel(splitter)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 2)

    def _init_filter_panel(self, parent):
        filter_container = QWidget()
        filter_layout = QVBoxLayout(filter_container)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        filter_layout.setSpacing(15)

        type_group = QGroupBox("提醒类型")
        type_layout = QVBoxLayout(type_group)
        type_layout.setSpacing(8)

        self.type_group = QButtonGroup(self)
        all_type_btn = QRadioButton("全部")
        all_type_btn.setChecked(True)
        all_type_btn.clicked.connect(lambda: self._on_filter_changed("all", self.current_status_filter))
        self.type_group.addButton(all_type_btn, 0)
        type_layout.addWidget(all_type_btn)

        type_colors = {
            "medication": "#2196F3",
            "follow_up": "#FF9800",
            "checkup": "#4CAF50",
            "vaccination": "#9C27B0",
            "other": "#9E9E9E"
        }

        for idx, (type_key, type_name) in enumerate(REMINDER_TYPES.items(), start=1):
            btn = QRadioButton(type_name)
            color = type_colors.get(type_key, "#9E9E9E")
            btn.setStyleSheet(f"QRadioButton::indicator {{ background-color: {color}; border-radius: 5px; }}")
            btn.clicked.connect(lambda _, t=type_key: self._on_filter_changed(t, self.current_status_filter))
            self.type_group.addButton(btn, idx)
            type_layout.addWidget(btn)

        filter_layout.addWidget(type_group)

        status_group = QGroupBox("状态筛选")
        status_layout = QVBoxLayout(status_group)
        status_layout.setSpacing(8)

        self.status_group = QButtonGroup(self)
        all_status_btn = QRadioButton("全部")
        all_status_btn.setChecked(True)
        all_status_btn.clicked.connect(lambda: self._on_filter_changed(self.current_type_filter, "all"))
        self.status_group.addButton(all_status_btn, 0)
        status_layout.addWidget(all_status_btn)

        pending_btn = QRadioButton("未完成")
        pending_btn.clicked.connect(lambda: self._on_filter_changed(self.current_type_filter, "pending"))
        self.status_group.addButton(pending_btn, 1)
        status_layout.addWidget(pending_btn)

        completed_btn = QRadioButton("已完成")
        completed_btn.clicked.connect(lambda: self._on_filter_changed(self.current_type_filter, "completed"))
        self.status_group.addButton(completed_btn, 2)
        status_layout.addWidget(completed_btn)

        filter_layout.addWidget(status_group)

        test_btn = QPushButton("测试提醒通知")
        test_btn.setObjectName("accentButton")
        test_btn.clicked.connect(self._on_test_notification)
        filter_layout.addWidget(test_btn)

        filter_layout.addStretch()

        parent.addWidget(filter_container)

    def _init_table_panel(self, parent):
        table_container = QWidget()
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(10)

        header_layout = QHBoxLayout()
        title_label = QLabel("提醒列表")
        title_label.setObjectName("sectionTitle")
        title_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['primary']};")
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        self.count_label = QLabel("共 0 条记录")
        header_layout.addWidget(self.count_label)

        table_layout.addLayout(header_layout)

        self.reminders_table = QTableWidget()
        self.reminders_table.setColumnCount(7)
        self.reminders_table.setHorizontalHeaderLabels([
            "类型", "标题", "描述", "提醒时间", "重复频率", "状态", "操作"
        ])
        self.reminders_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.reminders_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.reminders_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.reminders_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.reminders_table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)
        self.reminders_table.verticalHeader().setVisible(False)
        self.reminders_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.reminders_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.reminders_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.reminders_table.setSortingEnabled(True)
        self.reminders_table.setAlternatingRowColors(True)
        self.reminders_table.cellClicked.connect(self._on_table_cell_clicked)
        self.reminders_table.itemSelectionChanged.connect(self._on_table_selection_changed)
        table_layout.addWidget(self.reminders_table)

        parent.addWidget(table_container)

    def _init_form_panel(self, parent):
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(10)

        self.form_title_label = QLabel("添加提醒")
        self.form_title_label.setObjectName("sectionTitle")
        self.form_title_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['primary']};")
        form_layout.addWidget(self.form_title_label)

        form_group = QGroupBox()
        form_group_layout = QFormLayout(form_group)
        form_group_layout.setSpacing(12)

        self.member_combo = QComboBox()
        form_group_layout.addRow("选择成员：", self.member_combo)

        self.type_combo = QComboBox()
        for type_key, type_name in REMINDER_TYPES.items():
            self.type_combo.addItem(type_name, type_key)
        form_group_layout.addRow("提醒类型：", self.type_combo)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("请输入提醒标题")
        form_group_layout.addRow("标题：", self.title_edit)

        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText("请输入提醒描述（可选）")
        self.description_edit.setFixedHeight(80)
        form_group_layout.addRow("描述：", self.description_edit)

        self.reminder_time_edit = QDateTimeEdit()
        self.reminder_time_edit.setCalendarPopup(True)
        self.reminder_time_edit.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
        self.reminder_time_edit.setDateTime(QDateTime.currentDateTime())
        form_group_layout.addRow("提醒时间：", self.reminder_time_edit)

        self.repeat_combo = QComboBox()
        repeat_options = [
            ("一次", "once"),
            ("每日", "daily"),
            ("每周", "weekly"),
            ("每月", "monthly"),
            ("工作日", "weekday"),
            ("周末", "weekend"),
            ("每小时", "hourly"),
            ("每4小时", "every_4_hours"),
            ("每6小时", "every_6_hours"),
            ("每8小时", "every_8_hours"),
            ("每12小时", "every_12_hours"),
        ]
        for display, value in repeat_options:
            self.repeat_combo.addItem(display, value)
        form_group_layout.addRow("重复频率：", self.repeat_combo)

        self.enabled_combo = QComboBox()
        self.enabled_combo.addItem("启用", 1)
        self.enabled_combo.addItem("禁用", 0)
        form_group_layout.addRow("状态：", self.enabled_combo)

        form_layout.addWidget(form_group)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        self.save_btn = QPushButton("保存")
        self.save_btn.setObjectName("primaryButton")
        self.save_btn.clicked.connect(self._on_save_clicked)
        btn_layout.addWidget(self.save_btn)

        self.clear_btn = QPushButton("清空")
        self.clear_btn.setObjectName("secondaryButton")
        self.clear_btn.clicked.connect(self.clear_form)
        btn_layout.addWidget(self.clear_btn)

        self.cancel_btn = QPushButton("取消编辑")
        self.cancel_btn.setObjectName("secondaryButton")
        self.cancel_btn.clicked.connect(self.clear_form)
        self.cancel_btn.setVisible(False)
        btn_layout.addWidget(self.cancel_btn)

        form_layout.addLayout(btn_layout)
        form_layout.addStretch()

        parent.addWidget(form_container)

    def _get_type_color(self, reminder_type):
        type_colors = {
            "medication": "#2196F3",
            "follow_up": "#FF9800",
            "checkup": "#4CAF50",
            "vaccination": "#9C27B0",
            "other": "#9E9E9E"
        }
        return type_colors.get(reminder_type, "#9E9E9E")

    def _get_repeat_display(self, repeat_value):
        repeat_map = {
            "once": "一次",
            "daily": "每日",
            "weekly": "每周",
            "monthly": "每月",
            "weekday": "工作日",
            "weekend": "周末",
            "hourly": "每小时",
            "every_4_hours": "每4小时",
            "every_6_hours": "每6小时",
            "every_8_hours": "每8小时",
            "every_12_hours": "每12小时",
        }
        return repeat_map.get(repeat_value, repeat_value)

    def _apply_filters(self):
        filtered = []
        for reminder in self.reminders:
            if self.current_type_filter != "all":
                if reminder.get("reminder_type") != self.current_type_filter:
                    continue

            if self.current_status_filter != "all":
                is_completed = reminder.get("is_completed", 0) == 1
                if self.current_status_filter == "completed" and not is_completed:
                    continue
                if self.current_status_filter == "pending" and is_completed:
                    continue

            filtered.append(reminder)

        self._populate_table(filtered)
        return filtered

    def _populate_table(self, reminders_list):
        self.reminders_table.setSortingEnabled(False)
        self.reminders_table.setRowCount(len(reminders_list))

        for row, reminder in enumerate(reminders_list):
            reminder_type = reminder.get("reminder_type", "other")
            type_name = REMINDER_TYPES.get(reminder_type, "其他提醒")
            type_color = self._get_type_color(reminder_type)

            type_item = QTableWidgetItem(type_name)
            type_item.setData(Qt.UserRole, reminder)
            type_item.setForeground(QBrush(QColor("#FFFFFF")))
            type_item.setBackground(QBrush(QColor(type_color)))
            type_item.setTextAlignment(Qt.AlignCenter)
            font = type_item.font()
            font.setBold(True)
            type_item.setFont(font)
            self.reminders_table.setItem(row, 0, type_item)

            self.reminders_table.setItem(row, 1, QTableWidgetItem(reminder.get("title", "")))
            self.reminders_table.setItem(row, 2, QTableWidgetItem(reminder.get("description", "")))
            self.reminders_table.setItem(row, 3, QTableWidgetItem(reminder.get("reminder_time", "")))

            repeat_value = reminder.get("repeat_interval", "once")
            self.reminders_table.setItem(row, 4, QTableWidgetItem(self._get_repeat_display(repeat_value)))

            is_completed = reminder.get("is_completed", 0) == 1
            is_enabled = reminder.get("is_enabled", 1) == 1
            if is_completed:
                status_item = QTableWidgetItem("已完成")
                status_item.setForeground(QBrush(QColor("#4CAF50")))
            elif not is_enabled:
                status_item = QTableWidgetItem("已禁用")
                status_item.setForeground(QBrush(QColor("#9E9E9E")))
            else:
                status_item = QTableWidgetItem("待提醒")
                status_item.setForeground(QBrush(QColor("#FF9800")))
            status_item.setTextAlignment(Qt.AlignCenter)
            self.reminders_table.setItem(row, 5, status_item)

            btn_container = QWidget()
            btn_layout = QHBoxLayout(btn_container)
            btn_layout.setContentsMargins(2, 2, 2, 2)
            btn_layout.setSpacing(4)

            edit_btn = QPushButton("编辑")
            edit_btn.setObjectName("secondaryButton")
            edit_btn.setFixedHeight(24)
            edit_btn.setFixedWidth(50)
            edit_btn.clicked.connect(lambda _, r=reminder: self.select_reminder(r))
            btn_layout.addWidget(edit_btn)

            delete_btn = QPushButton("删除")
            delete_btn.setObjectName("dangerButton")
            delete_btn.setFixedHeight(24)
            delete_btn.setFixedWidth(50)
            delete_btn.clicked.connect(lambda _, r=reminder: self._on_delete_reminder(r))
            btn_layout.addWidget(delete_btn)

            complete_btn = QPushButton("完成")
            complete_btn.setObjectName("accentButton")
            complete_btn.setFixedHeight(24)
            complete_btn.setFixedWidth(50)
            complete_btn.setEnabled(not is_completed)
            complete_btn.clicked.connect(lambda _, r=reminder: self._on_mark_completed(r))
            btn_layout.addWidget(complete_btn)

            btn_layout.addStretch()
            self.reminders_table.setCellWidget(row, 6, btn_container)

        self.reminders_table.setSortingEnabled(True)
        self.count_label.setText(f"共 {len(reminders_list)} 条记录")

    def _on_filter_changed(self, type_filter, status_filter):
        self.current_type_filter = type_filter
        self.current_status_filter = status_filter
        self.filter_changed.emit(type_filter, status_filter)
        self._apply_filters()

    def _on_test_notification(self):
        reminder_type = self.type_combo.currentData() if self.type_combo.count() > 0 else "other"
        self.test_notification.emit(reminder_type)

    def _on_save_clicked(self):
        form_data = self.get_reminder_form_data()
        if not form_data:
            return

        if self.current_reminder and self.current_reminder.get("id"):
            self.update_reminder.emit(self.current_reminder["id"], form_data)
        else:
            self.add_reminder.emit(form_data)

        self.clear_form()

    def _on_delete_reminder(self, reminder):
        reminder_id = reminder.get("id")
        if not reminder_id:
            return

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除提醒 '{reminder.get('title', '')}' 吗？\n删除后将无法恢复。",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.delete_reminder.emit(reminder_id)

    def _on_mark_completed(self, reminder):
        reminder_id = reminder.get("id")
        if not reminder_id:
            return

        self.mark_completed.emit(reminder_id)

    def _on_table_cell_clicked(self, row, column):
        pass

    def _on_table_selection_changed(self):
        selected_items = self.reminders_table.selectedItems()
        if selected_items:
            item = selected_items[0]
            if item:
                reminder = item.data(Qt.UserRole)
                if reminder:
                    self.select_reminder(reminder)

    def set_reminders(self, reminders_list):
        self.reminders = []
        for r in reminders_list:
            if hasattr(r, 'to_dict'):
                self.reminders.append({
                    "id": r.id,
                    "member_id": r.member_id,
                    "reminder_type": r.reminder_type,
                    "title": r.title,
                    "description": r.description,
                    "reminder_time": r.reminder_time,
                    "repeat_interval": r.repeat_interval,
                    "is_enabled": r.is_enabled,
                    "is_completed": r.is_completed,
                })
            else:
                self.reminders.append(r)
        self._apply_filters()

    def set_members(self, members_list):
        self.member_combo.clear()
        self.members = []
        for m in members_list:
            if hasattr(m, 'name'):
                member_dict = {
                    "id": m.id,
                    "name": m.name,
                    "relation": m.relation
                }
                self.members.append(member_dict)
                display_text = f"{m.name} ({m.relation})"
                self.member_combo.addItem(display_text, m.id)
            else:
                self.members.append(m)
                display_text = f"{m.get('name', '')} ({m.get('relation', '')})"
                self.member_combo.addItem(display_text, m.get("id"))

    def get_reminder_form_data(self):
        title = self.title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "提示", "请输入提醒标题")
            self.title_edit.setFocus()
            return None

        reminder_time = self.reminder_time_edit.dateTime().toString("yyyy-MM-dd HH:mm:ss")
        if not reminder_time:
            QMessageBox.warning(self, "提示", "请选择提醒时间")
            self.reminder_time_edit.setFocus()
            return None

        member_id = self.member_combo.currentData()
        if member_id is None and self.member_combo.count() > 0:
            QMessageBox.warning(self, "提示", "请选择成员")
            self.member_combo.setFocus()
            return None

        return {
            "member_id": member_id,
            "reminder_type": self.type_combo.currentData(),
            "title": title,
            "description": self.description_edit.toPlainText().strip(),
            "reminder_time": reminder_time,
            "repeat_interval": self.repeat_combo.currentData(),
            "is_enabled": self.enabled_combo.currentData(),
        }

    def clear_form(self):
        self.current_reminder = None
        self.title_edit.clear()
        self.description_edit.clear()
        self.reminder_time_edit.setDateTime(QDateTime.currentDateTime())
        self.type_combo.setCurrentIndex(0)
        self.repeat_combo.setCurrentIndex(0)
        self.enabled_combo.setCurrentIndex(0)
        if self.member_combo.count() > 0:
            self.member_combo.setCurrentIndex(0)

        self.form_title_label.setText("添加提醒")
        self.cancel_btn.setVisible(False)
        self.save_btn.setText("保存")
        self.reminders_table.clearSelection()

    def select_reminder(self, reminder):
        self.current_reminder = reminder
        self.form_title_label.setText("编辑提醒")
        self.cancel_btn.setVisible(True)
        self.save_btn.setText("更新")

        member_id = reminder.get("member_id")
        if member_id is not None:
            index = self.member_combo.findData(member_id)
            if index >= 0:
                self.member_combo.setCurrentIndex(index)

        reminder_type = reminder.get("reminder_type", "other")
        index = self.type_combo.findData(reminder_type)
        if index >= 0:
            self.type_combo.setCurrentIndex(index)

        self.title_edit.setText(reminder.get("title", ""))
        self.description_edit.setPlainText(reminder.get("description", ""))

        reminder_time_str = reminder.get("reminder_time", "")
        if reminder_time_str:
            try:
                dt = QDateTime.fromString(reminder_time_str, "yyyy-MM-dd HH:mm:ss")
                if not dt.isValid():
                    dt = QDateTime.fromString(reminder_time_str, "yyyy-MM-dd HH:mm")
                if dt.isValid():
                    self.reminder_time_edit.setDateTime(dt)
            except:
                pass

        repeat_interval = reminder.get("repeat_interval", "once")
        index = self.repeat_combo.findData(repeat_interval)
        if index >= 0:
            self.repeat_combo.setCurrentIndex(index)

        is_enabled = reminder.get("is_enabled", 1)
        index = self.enabled_combo.findData(is_enabled)
        if index >= 0:
            self.enabled_combo.setCurrentIndex(index)
