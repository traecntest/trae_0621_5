from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime, timedelta
from PySide6.QtWidgets import QMessageBox, QTableWidgetItem
from PySide6.QtGui import QColor, QBrush
from view.reminder_page import ReminderPage
from model.dao import ReminderDAO, FamilyMemberDAO
from model.models import Reminder, FamilyMember
from reminder.reminder_manager import ReminderManager
from reminder.notifier import Notifier
from config import REMINDER_TYPES, REPEAT_INTERVALS, COLORS
from utils.helpers import parse_datetime, format_datetime


class ReminderController:
    def __init__(self, view: ReminderPage, db=None, reminder_manager=None):
        self.view = view
        self.reminder_dao = ReminderDAO()
        self.member_dao = FamilyMemberDAO()
        self.reminder_manager = reminder_manager if reminder_manager else ReminderManager()
        self.current_member_id: Optional[int] = None
        self.current_filter_type: str = "all"
        self.current_filter_status: str = "all"
        self.current_reminder: Optional[Reminder] = None
        self._notifier = Notifier()
        self._connect_signals()
        self.load_members()
        self.load_reminders()

    def _connect_signals(self):
        self.view.add_reminder.connect(self._on_add_reminder)
        self.view.update_reminder.connect(self._on_update_reminder)
        self.view.delete_reminder.connect(self.on_delete_reminder)
        self.view.mark_completed.connect(self.on_complete_reminder)
        self.view.test_notification.connect(self.on_test_reminder)
        self.view.filter_changed.connect(self._on_filter_changed)
        self.view.save_btn.clicked.connect(self.on_save_reminder)
        self.view.clear_btn.clicked.connect(self.on_clear_form)
        self.view.cancel_btn.clicked.connect(self.on_clear_form)

    def load_members(self):
        members = self.member_dao.get_all()
        self.view.set_members(members)

    def load_reminders(self):
        reminders = self.reminder_manager.get_all_reminders(include_completed=True)
        if self.current_member_id:
            reminders = [r for r in reminders if r.member_id == self.current_member_id]
        filtered_reminders = self._apply_filters(reminders)
        self.view.set_reminders(filtered_reminders)

    def on_filter_type_changed(self, filter_type: str):
        self.current_filter_type = filter_type
        self.load_reminders()

    def on_filter_status_changed(self, filter_status: str):
        self.current_filter_status = filter_status
        self.load_reminders()

    def _on_filter_changed(self, type_filter: str, status_filter: str):
        self.current_filter_type = type_filter
        self.current_filter_status = status_filter
        self.load_reminders()

    def on_test_reminder(self, reminder_type: str = "other"):
        try:
            self.reminder_manager.test_notification(reminder_type)
            self._show_toast("测试成功", "测试通知已发送，请查看桌面通知", reminder_type)
        except Exception as e:
            QMessageBox.warning(self.view, "错误", f"测试通知失败: {str(e)}")

    def on_save_reminder(self):
        form_data = self.view.get_reminder_form_data()
        if not form_data:
            return

        is_valid, error_msg = self._validate_form(form_data)
        if not is_valid:
            QMessageBox.warning(self.view, "验证失败", error_msg)
            return

        try:
            if self.current_reminder and self.current_reminder.id:
                reminder = self.reminder_manager.get_reminder(self.current_reminder.id)
                if reminder:
                    reminder.member_id = form_data.get("member_id", reminder.member_id)
                    reminder.reminder_type = form_data.get("reminder_type", reminder.reminder_type)
                    reminder.title = form_data.get("title", reminder.title)
                    reminder.description = form_data.get("description", reminder.description)
                    reminder.reminder_time = form_data.get("reminder_time", reminder.reminder_time)
                    reminder.repeat_interval = form_data.get("repeat_interval", reminder.repeat_interval)
                    reminder.is_enabled = form_data.get("is_enabled", reminder.is_enabled)
                    self.reminder_manager.update_reminder(reminder)
                    self._show_toast("更新成功", f"提醒 '{reminder.title}' 已更新", reminder.reminder_type)
            else:
                reminder = Reminder(
                    member_id=form_data.get("member_id"),
                    reminder_type=form_data.get("reminder_type", "other"),
                    title=form_data.get("title", ""),
                    description=form_data.get("description", ""),
                    reminder_time=form_data.get("reminder_time", ""),
                    repeat_interval=form_data.get("repeat_interval", "once"),
                    is_enabled=form_data.get("is_enabled", 1),
                )
                self.reminder_manager.add_reminder(reminder)
                self._show_toast("添加成功", f"提醒 '{reminder.title}' 已添加", reminder.reminder_type)

            self.load_reminders()
            self.on_clear_form()
        except Exception as e:
            QMessageBox.warning(self.view, "错误", f"保存提醒失败: {str(e)}")

    def _on_add_reminder(self, data: Dict[str, Any]):
        self.on_save_reminder()

    def _on_update_reminder(self, reminder_id: int, data: Dict[str, Any]):
        self.on_save_reminder()

    def on_edit_reminder(self, reminder_id: int):
        reminder = self.reminder_manager.get_reminder(reminder_id)
        if reminder:
            self.current_reminder = reminder
            reminder_dict = {
                "id": reminder.id,
                "member_id": reminder.member_id,
                "reminder_type": reminder.reminder_type,
                "title": reminder.title,
                "description": reminder.description,
                "reminder_time": reminder.reminder_time,
                "repeat_interval": reminder.repeat_interval,
                "is_enabled": reminder.is_enabled,
                "is_completed": reminder.is_completed,
            }
            self.view.select_reminder(reminder_dict)

    def on_delete_reminder(self, reminder_id: int):
        reminder = self.reminder_manager.get_reminder(reminder_id)
        if not reminder:
            return

        reply = QMessageBox.question(
            self.view, "确认删除",
            f"确定要删除提醒 '{reminder.title}' 吗？\n删除后将无法恢复。",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                self.reminder_manager.delete_reminder(reminder_id)
                self.load_reminders()
                if self.current_reminder and self.current_reminder.id == reminder_id:
                    self.on_clear_form()
                self._show_toast("删除成功", f"提醒 '{reminder.title}' 已删除", "other")
            except Exception as e:
                QMessageBox.warning(self.view, "错误", f"删除提醒失败: {str(e)}")

    def on_complete_reminder(self, reminder_id: int):
        reminder = self.reminder_manager.get_reminder(reminder_id)
        if not reminder:
            return

        try:
            self.reminder_manager.mark_reminder_completed(reminder_id)
            self.load_reminders()
            self._show_toast("已完成", f"提醒 '{reminder.title}' 已标记为完成", reminder.reminder_type)
        except Exception as e:
            QMessageBox.warning(self.view, "错误", f"标记完成失败: {str(e)}")

    def on_row_selected(self, reminder_id: int):
        self.on_edit_reminder(reminder_id)

    def on_clear_form(self):
        self.current_reminder = None
        self.view.clear_form()

    def _validate_form(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        if not data.get("title"):
            return False, "请输入提醒标题"

        reminder_time = data.get("reminder_time")
        if not reminder_time:
            return False, "请选择提醒时间"

        parsed_time = parse_datetime(reminder_time)
        if not parsed_time:
            return False, "提醒时间格式不正确"

        if not data.get("member_id") and self.view.member_combo.count() > 0:
            return False, "请选择成员"

        return True, ""

    def _apply_filters(self, reminders: List[Reminder]) -> List[Reminder]:
        filtered = []
        for reminder in reminders:
            if self.current_filter_type != "all":
                if reminder.reminder_type != self.current_filter_type:
                    continue

            if self.current_filter_status != "all":
                is_completed = reminder.is_completed == 1
                if self.current_filter_status == "completed" and not is_completed:
                    continue
                if self.current_filter_status == "pending" and is_completed:
                    continue

            filtered.append(reminder)

        return filtered

    def _show_toast(self, title: str, message: str, reminder_type: str = "other"):
        self._notifier.show_notification(title, message, reminder_type)

    def refresh(self):
        self.load_members()
        self.load_reminders()

    def set_current_member(self, member_id: int):
        self.current_member_id = member_id
        self.load_reminders()

    def load_all_data(self):
        self.load_members()
        self.load_reminders()
