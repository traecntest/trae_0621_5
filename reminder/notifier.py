import sys
import os
from typing import Optional, Callable
from datetime import datetime
import logging
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGraphicsOpacityEffect, QFrame
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QSize
from PySide6.QtGui import QGuiApplication, QIcon, QFont, QColor
from config import COLORS, FONT_FAMILY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NotificationBubble(QFrame):
    def __init__(self, title: str, message: str, reminder_type: str = "other", 
                 on_click: Optional[Callable] = None, on_close: Optional[Callable] = None):
        super().__init__()
        self.title = title
        self.message = message
        self.reminder_type = reminder_type
        self.on_click = on_click
        self.on_close = on_close
        self._duration = 8000

        self._init_ui()
        self._setup_animation()

    def _init_ui(self):
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(360, 120)

        type_colors = {
            "medication": COLORS["primary"],
            "follow_up": COLORS["accent"],
            "checkup": COLORS["secondary"],
            "vaccination": "#9C27B0",
            "other": COLORS["primary"],
        }
        accent_color = type_colors.get(self.reminder_type, COLORS["primary"])

        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid {COLORS["border"]};
            }}
            QFrame#accentBar {{
                background-color: {accent_color};
                border-radius: 12px 0 0 12px;
                border: none;
            }}
            QLabel#title {{
                color: {COLORS["text_primary"]};
                font-family: {FONT_FAMILY};
                font-size: 14px;
                font-weight: bold;
            }}
            QLabel#message {{
                color: {COLORS["text_secondary"]};
                font-family: {FONT_FAMILY};
                font-size: 12px;
            }}
            QLabel#typeIcon {{
                color: white;
                font-family: {FONT_FAMILY};
                font-size: 20px;
                font-weight: bold;
            }}
            QPushButton#closeBtn {{
                background-color: transparent;
                color: {COLORS["text_secondary"]};
                border: none;
                font-size: 16px;
                padding: 4px;
                border-radius: 4px;
            }}
            QPushButton#closeBtn:hover {{
                background-color: #f0f0f0;
                color: {COLORS["danger"]};
            }}
        """)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        accent_bar = QFrame()
        accent_bar.setObjectName("accentBar")
        accent_bar.setFixedWidth(8)
        main_layout.addWidget(accent_bar)

        icon_layout = QVBoxLayout()
        icon_layout.setContentsMargins(12, 16, 8, 16)
        icon_label = QLabel("🔔")
        icon_label.setObjectName("typeIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_layout.addWidget(icon_label)
        icon_layout.addStretch()
        main_layout.addLayout(icon_layout)

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(8, 12, 12, 12)
        content_layout.setSpacing(4)

        header_layout = QHBoxLayout()
        title_label = QLabel(self.title)
        title_label.setObjectName("title")
        title_label.setWordWrap(True)
        header_layout.addWidget(title_label, 1)

        close_btn = QPushButton("×")
        close_btn.setObjectName("closeBtn")
        close_btn.setFixedSize(24, 24)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn, 0, Qt.AlignTop)

        content_layout.addLayout(header_layout)

        message_label = QLabel(self.message)
        message_label.setObjectName("message")
        message_label.setWordWrap(True)
        content_layout.addWidget(message_label, 1)

        time_label = QLabel(datetime.now().strftime("%H:%M"))
        time_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
        time_label.setAlignment(Qt.AlignRight)
        content_layout.addWidget(time_label)

        main_layout.addLayout(content_layout, 1)

        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0.0)

    def _setup_animation(self):
        self.show_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.show_animation.setDuration(300)
        self.show_animation.setStartValue(0.0)
        self.show_animation.setEndValue(1.0)

        self.hide_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.hide_animation.setDuration(300)
        self.hide_animation.setStartValue(1.0)
        self.hide_animation.setEndValue(0.0)
        self.hide_animation.finished.connect(self.close)

        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.start_hide_animation)

    def show_notification(self):
        screen = QGuiApplication.primaryScreen()
        if screen:
            screen_geometry = screen.availableGeometry()
            x = screen_geometry.width() - self.width() - 20
            y = screen_geometry.height() - self.height() - 20
            self.move(QPoint(x, y))

        self.show()
        self.show_animation.start()
        self.hide_timer.start(self._duration)

    def start_hide_animation(self):
        self.hide_animation.start()

    def enterEvent(self, event):
        self.hide_timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hide_timer.start(self._duration)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.on_click:
            try:
                self.on_click()
            except Exception as e:
                logger.error(f"Notification click handler error: {e}")
        super().mousePressEvent(event)

    def closeEvent(self, event):
        if self.on_close:
            try:
                self.on_close()
            except Exception as e:
                logger.error(f"Notification close handler error: {e}")
        super().closeEvent(event)


class Notifier:
    _instance = None
    _active_notifications = []

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True

    def show_notification(self, title: str, message: str, reminder_type: str = "other",
                         on_click: Optional[Callable] = None, 
                         on_close: Optional[Callable] = None) -> NotificationBubble:
        app = QApplication.instance()
        if app is None:
            logger.warning("QApplication not initialized, notification will not be shown")
            return None

        bubble = NotificationBubble(title, message, reminder_type, on_click, on_close)
        
        for i, existing in enumerate(self._active_notifications):
            if not existing.isVisible():
                self._active_notifications.pop(i)

        self._active_notifications.append(bubble)
        self._reposition_notifications()

        bubble.show_notification()
        logger.info(f"Notification shown: {title}")

        return bubble

    def _reposition_notifications(self):
        visible_notifications = [n for n in self._active_notifications if n.isVisible()]
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return

        screen_geometry = screen.availableGeometry()
        base_x = screen_geometry.width() - 380
        base_y = screen_geometry.height() - 140

        for i, bubble in enumerate(reversed(visible_notifications)):
            y = base_y - i * 130
            if y > 20:
                bubble.move(QPoint(base_x, y))

    def show_medication_reminder(self, drug_name: str, dosage: str = "", 
                                  frequency: str = "", on_click: Optional[Callable] = None):
        message = f"请服用 {drug_name}"
        if dosage:
            message += f"，剂量：{dosage}"
        if frequency:
            message += f" ({frequency})"
        return self.show_notification("服药提醒", message, "medication", on_click)

    def show_follow_up_reminder(self, hospital: str, department: str = "", 
                                 doctor: str = "", on_click: Optional[Callable] = None):
        message = f"复诊医院：{hospital}"
        if department:
            message += f"，科室：{department}"
        if doctor:
            message += f"，医生：{doctor}"
        return self.show_notification("复诊提醒", message, "follow_up", on_click)

    def show_checkup_reminder(self, checkup_type: str, hospital: str = "", 
                               on_click: Optional[Callable] = None):
        message = f"请按时进行{checkup_type}"
        if hospital:
            message += f"，医院：{hospital}"
        return self.show_notification("体检提醒", message, "checkup", on_click)

    def show_vaccination_reminder(self, vaccine_name: str, hospital: str = "", 
                                   on_click: Optional[Callable] = None):
        message = f"请按时接种 {vaccine_name}"
        if hospital:
            message += f"，接种点：{hospital}"
        return self.show_notification("疫苗提醒", message, "vaccination", on_click)

    def show_custom_reminder(self, title: str, message: str, 
                              on_click: Optional[Callable] = None):
        return self.show_notification(title, message, "other", on_click)
