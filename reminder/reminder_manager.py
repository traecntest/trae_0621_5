import logging
from typing import List, Optional, Dict, Any, Callable
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from apscheduler.job import Job
from model.dao import ReminderDAO, FamilyMemberDAO
from model.models import Reminder
from .notifier import Notifier

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReminderManager:
    _instance = None
    _scheduler = None
    _jobs = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self._reminder_dao = ReminderDAO()
        self._member_dao = FamilyMemberDAO()
        self._notifier = Notifier()

        try:
            self._scheduler = BackgroundScheduler(timezone="Asia/Shanghai")
            self._scheduler.start()
            logger.info("APScheduler started successfully")
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
            self._scheduler = None

        self._load_reminders()

    def _load_reminders(self):
        if not self._scheduler:
            return

        try:
            reminders = self._reminder_dao.get_all(include_completed=False)
            for reminder in reminders:
                self._schedule_reminder(reminder)
            logger.info(f"Loaded {len(reminders)} reminders")
        except Exception as e:
            logger.error(f"Failed to load reminders: {e}")

    def _schedule_reminder(self, reminder: Reminder):
        if not self._scheduler or not reminder.is_enabled or reminder.is_completed:
            return

        try:
            reminder_time = datetime.strptime(reminder.reminder_time, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            try:
                reminder_time = datetime.strptime(reminder.reminder_time, "%Y-%m-%d %H:%M")
            except ValueError:
                try:
                    reminder_time = datetime.strptime(reminder.reminder_time, "%Y-%m-%d")
                    reminder_time = reminder_time.replace(hour=8, minute=0)
                except ValueError:
                    logger.error(f"Invalid reminder time format: {reminder.reminder_time}")
                    return

        now = datetime.now()

        if reminder_time < now:
            if reminder.repeat_interval:
                reminder_time = self._calculate_next_time(reminder_time, reminder.repeat_interval)
                if reminder_time is None:
                    return
            else:
                self._reminder_dao.mark_completed(reminder.id)
                return

        trigger = self._create_trigger(reminder_time, reminder.repeat_interval)
        if trigger is None:
            return

        try:
            job = self._scheduler.add_job(
                self._trigger_reminder,
                trigger=trigger,
                args=[reminder],
                id=f"reminder_{reminder.id}",
                replace_existing=True,
                misfire_grace_time=3600,
            )
            self._jobs[reminder.id] = job
            logger.info(f"Scheduled reminder {reminder.id}: {reminder.title} at {reminder_time}")
        except Exception as e:
            logger.error(f"Failed to schedule reminder {reminder.id}: {e}")

    def _create_trigger(self, reminder_time: datetime, repeat_interval: str):
        if not repeat_interval or repeat_interval == "once":
            return DateTrigger(run_date=reminder_time)

        interval_map = {
            "daily": timedelta(days=1),
            "weekly": timedelta(weeks=1),
            "monthly": timedelta(days=30),
            "hourly": timedelta(hours=1),
            "every_12_hours": timedelta(hours=12),
            "every_8_hours": timedelta(hours=8),
            "every_6_hours": timedelta(hours=6),
            "every_4_hours": timedelta(hours=4),
        }

        if repeat_interval in interval_map:
            interval = interval_map[repeat_interval]
            return IntervalTrigger(
                start_date=reminder_time,
                seconds=interval.total_seconds()
            )

        if repeat_interval == "weekday":
            return CronTrigger(
                day_of_week='mon-fri',
                hour=reminder_time.hour,
                minute=reminder_time.minute
            )

        if repeat_interval == "weekend":
            return CronTrigger(
                day_of_week='sat,sun',
                hour=reminder_time.hour,
                minute=reminder_time.minute
            )

        return DateTrigger(run_date=reminder_time)

    def _calculate_next_time(self, base_time: datetime, repeat_interval: str) -> Optional[datetime]:
        now = datetime.now()
        next_time = base_time

        interval_map = {
            "daily": timedelta(days=1),
            "weekly": timedelta(weeks=1),
            "monthly": timedelta(days=30),
            "hourly": timedelta(hours=1),
            "every_12_hours": timedelta(hours=12),
            "every_8_hours": timedelta(hours=8),
            "every_6_hours": timedelta(hours=6),
            "every_4_hours": timedelta(hours=4),
        }

        while next_time < now:
            if repeat_interval in interval_map:
                next_time += interval_map[repeat_interval]
            else:
                next_time += timedelta(days=1)

            if next_time > now + timedelta(days=365):
                return None

        return next_time

    def _trigger_reminder(self, reminder: Reminder):
        try:
            member_name = ""
            if reminder.member_id:
                member = self._member_dao.get_by_id(reminder.member_id)
                if member:
                    member_name = member.name

            title = reminder.title
            if member_name:
                title = f"[{member_name}] {title}"

            message = reminder.description or ""

            on_click = lambda rid=reminder.id: self._on_reminder_clicked(rid)
            on_close = lambda rid=reminder.id: self._on_reminder_closed(rid)

            self._notifier.show_notification(
                title=title,
                message=message,
                reminder_type=reminder.reminder_type,
                on_click=on_click,
                on_close=on_close
            )

            logger.info(f"Triggered reminder: {reminder.title}")

            if not reminder.repeat_interval or reminder.repeat_interval == "once":
                self._reminder_dao.mark_completed(reminder.id)
                self._unschedule_reminder(reminder.id)

        except Exception as e:
            logger.error(f"Error triggering reminder {reminder.id}: {e}")

    def _on_reminder_clicked(self, reminder_id: int):
        try:
            logger.info(f"Reminder {reminder_id} clicked")
        except Exception as e:
            logger.error(f"Error handling reminder click: {e}")

    def _on_reminder_closed(self, reminder_id: int):
        try:
            logger.info(f"Reminder {reminder_id} closed")
        except Exception as e:
            logger.error(f"Error handling reminder close: {e}")

    def add_reminder(self, reminder: Reminder) -> int:
        reminder_id = self._reminder_dao.add(reminder)
        reminder.id = reminder_id
        self._schedule_reminder(reminder)
        return reminder_id

    def update_reminder(self, reminder: Reminder) -> bool:
        if not reminder.id:
            return False

        self._unschedule_reminder(reminder.id)
        success = self._reminder_dao.update(reminder)
        if success:
            self._schedule_reminder(reminder)
        return success

    def delete_reminder(self, reminder_id: int) -> bool:
        self._unschedule_reminder(reminder_id)
        return self._reminder_dao.delete(reminder_id)

    def _unschedule_reminder(self, reminder_id: int):
        if reminder_id in self._jobs:
            try:
                self._scheduler.remove_job(f"reminder_{reminder_id}")
                del self._jobs[reminder_id]
                logger.info(f"Unscheduled reminder {reminder_id}")
            except Exception as e:
                logger.error(f"Failed to unschedule reminder {reminder_id}: {e}")

    def get_reminder(self, reminder_id: int) -> Optional[Reminder]:
        return self._reminder_dao.get_by_id(reminder_id)

    def get_all_reminders(self, include_completed: bool = False) -> List[Reminder]:
        return self._reminder_dao.get_all(include_completed)

    def get_member_reminders(self, member_id: int, include_completed: bool = False) -> List[Reminder]:
        return self._reminder_dao.get_by_member_id(member_id, include_completed)

    def get_upcoming_reminders(self, hours: int = 24) -> List[Reminder]:
        return self._reminder_dao.get_upcoming(hours)

    def mark_reminder_completed(self, reminder_id: int) -> bool:
        self._unschedule_reminder(reminder_id)
        return self._reminder_dao.mark_completed(reminder_id)

    def pause_reminder(self, reminder_id: int) -> bool:
        if reminder_id in self._jobs:
            try:
                self._scheduler.pause_job(f"reminder_{reminder_id}")
                logger.info(f"Paused reminder {reminder_id}")
                return True
            except Exception as e:
                logger.error(f"Failed to pause reminder {reminder_id}: {e}")
        return False

    def resume_reminder(self, reminder_id: int) -> bool:
        if reminder_id in self._jobs:
            try:
                self._scheduler.resume_job(f"reminder_{reminder_id}")
                logger.info(f"Resumed reminder {reminder_id}")
                return True
            except Exception as e:
                logger.error(f"Failed to resume reminder {reminder_id}: {e}")
        return False

    def get_scheduled_jobs(self) -> List[Dict[str, Any]]:
        if not self._scheduler:
            return []

        jobs = []
        for job in self._scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run_time": job.next_run_time.strftime("%Y-%m-%d %H:%M:%S") if job.next_run_time else None,
                "trigger": str(job.trigger)
            })
        return jobs

    def shutdown(self):
        if self._scheduler:
            try:
                self._scheduler.shutdown()
                logger.info("Scheduler shutdown successfully")
            except Exception as e:
                logger.error(f"Error shutting down scheduler: {e}")

    def test_notification(self, reminder_type: str = "other"):
        test_reminder = Reminder(
            id=-1,
            reminder_type=reminder_type,
            title="测试提醒",
            description="这是一条测试通知，用于验证提醒功能是否正常工作。",
            reminder_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        self._trigger_reminder(test_reminder)
