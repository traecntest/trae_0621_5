from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from .database import Database
from .models import (
    FamilyMember, MedicalReport, HealthIndicator,
    MedicationRecord, Reminder, VisitRecord
)


class BaseDAO:
    def __init__(self):
        self.db = Database()


class FamilyMemberDAO(BaseDAO):
    def add(self, member: FamilyMember) -> int:
        data = member.to_dict()
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = list(data.values())
        sql = f"INSERT INTO family_members ({columns}) VALUES ({placeholders})"
        return self.db.execute_query(sql, tuple(values))

    def update(self, member: FamilyMember) -> bool:
        if not member.id:
            return False
        data = member.to_dict()
        data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        values = list(data.values()) + [member.id]
        sql = f"UPDATE family_members SET {set_clause} WHERE id = ?"
        self.db.execute_query(sql, tuple(values))
        return True

    def delete(self, member_id: int) -> bool:
        sql = "DELETE FROM family_members WHERE id = ?"
        self.db.execute_query(sql, (member_id,))
        return True

    def get_by_id(self, member_id: int) -> Optional[FamilyMember]:
        sql = "SELECT * FROM family_members WHERE id = ?"
        data = self.db.execute_select_one(sql, (member_id,))
        return FamilyMember.from_dict(data) if data else None

    def get_all(self) -> List[FamilyMember]:
        sql = "SELECT * FROM family_members ORDER BY id"
        rows = self.db.execute_select(sql)
        return [FamilyMember.from_dict(row) for row in rows]

    def search(self, keyword: str) -> List[FamilyMember]:
        sql = """
            SELECT * FROM family_members 
            WHERE name LIKE ? OR relation LIKE ? OR chronic_diseases LIKE ?
        """
        keyword = f"%{keyword}%"
        rows = self.db.execute_select(sql, (keyword, keyword, keyword))
        return [FamilyMember.from_dict(row) for row in rows]


class MedicalReportDAO(BaseDAO):
    def add(self, report: MedicalReport) -> int:
        data = report.to_dict()
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = list(data.values())
        sql = f"INSERT INTO medical_reports ({columns}) VALUES ({placeholders})"
        report_id = self.db.execute_query(sql, tuple(values))

        for indicator in report.indicators:
            indicator.report_id = report_id
            indicator.member_id = report.member_id
            indicator.measure_date = report.report_date
            HealthIndicatorDAO().add(indicator)

        return report_id

    def update(self, report: MedicalReport) -> bool:
        if not report.id:
            return False
        data = report.to_dict()
        data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        values = list(data.values()) + [report.id]
        sql = f"UPDATE medical_reports SET {set_clause} WHERE id = ?"
        self.db.execute_query(sql, tuple(values))
        return True

    def delete(self, report_id: int) -> bool:
        sql = "DELETE FROM medical_reports WHERE id = ?"
        self.db.execute_query(sql, (report_id,))
        return True

    def get_by_id(self, report_id: int) -> Optional[MedicalReport]:
        sql = "SELECT * FROM medical_reports WHERE id = ?"
        data = self.db.execute_select_one(sql, (report_id,))
        if data:
            report = MedicalReport.from_dict(data)
            report.indicators = HealthIndicatorDAO().get_by_report_id(report_id)
            return report
        return None

    def get_by_member_id(self, member_id: int) -> List[MedicalReport]:
        sql = "SELECT * FROM medical_reports WHERE member_id = ? ORDER BY report_date DESC"
        rows = self.db.execute_select(sql, (member_id,))
        reports = []
        for row in rows:
            report = MedicalReport.from_dict(row)
            report.indicators = HealthIndicatorDAO().get_by_report_id(row["id"])
            reports.append(report)
        return reports

    def search(self, keyword: str, member_id: Optional[int] = None) -> List[MedicalReport]:
        sql = """
            SELECT * FROM medical_reports 
            WHERE (hospital LIKE ? OR diagnosis LIKE ? OR conclusion LIKE ? 
                   OR report_type LIKE ? OR report_date LIKE ?)
        """
        params = [f"%{keyword}%"] * 5
        if member_id:
            sql += " AND member_id = ?"
            params.append(member_id)
        sql += " ORDER BY report_date DESC"
        rows = self.db.execute_select(sql, tuple(params))
        return [MedicalReport.from_dict(row) for row in rows]

    def mark_ocr_processed(self, report_id: int) -> bool:
        sql = "UPDATE medical_reports SET is_ocr_processed = 1 WHERE id = ?"
        self.db.execute_query(sql, (report_id,))
        return True


class HealthIndicatorDAO(BaseDAO):
    def add(self, indicator: HealthIndicator) -> int:
        data = indicator.to_dict()
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = list(data.values())
        sql = f"INSERT INTO health_indicators ({columns}) VALUES ({placeholders})"
        return self.db.execute_query(sql, tuple(values))

    def batch_add(self, indicators: List[HealthIndicator]) -> None:
        for indicator in indicators:
            self.add(indicator)

    def delete(self, indicator_id: int) -> bool:
        sql = "DELETE FROM health_indicators WHERE id = ?"
        self.db.execute_query(sql, (indicator_id,))
        return True

    def get_by_id(self, indicator_id: int) -> Optional[HealthIndicator]:
        sql = "SELECT * FROM health_indicators WHERE id = ?"
        data = self.db.execute_select_one(sql, (indicator_id,))
        return HealthIndicator.from_dict(data) if data else None

    def get_by_report_id(self, report_id: int) -> List[HealthIndicator]:
        sql = "SELECT * FROM health_indicators WHERE report_id = ? ORDER BY id"
        rows = self.db.execute_select(sql, (report_id,))
        return [HealthIndicator.from_dict(row) for row in rows]

    def get_by_member_and_indicator(
        self, member_id: int, indicator_code: str, category: Optional[str] = None
    ) -> List[HealthIndicator]:
        sql = """
            SELECT * FROM health_indicators 
            WHERE member_id = ? AND indicator_code = ?
        """
        params = [member_id, indicator_code]
        if category:
            sql += " AND indicator_category = ?"
            params.append(category)
        sql += " ORDER BY measure_date ASC"
        rows = self.db.execute_select(sql, tuple(params))
        return [HealthIndicator.from_dict(row) for row in rows]

    def get_by_member_and_category(
        self, member_id: int, category: str
    ) -> List[HealthIndicator]:
        sql = """
            SELECT * FROM health_indicators 
            WHERE member_id = ? AND indicator_category = ?
            ORDER BY measure_date ASC
        """
        rows = self.db.execute_select(sql, (member_id, category))
        return [HealthIndicator.from_dict(row) for row in rows]

    def get_latest_by_member(self, member_id: int, limit: int = 50) -> List[HealthIndicator]:
        sql = """
            SELECT * FROM health_indicators 
            WHERE member_id = ?
            ORDER BY measure_date DESC, id DESC
            LIMIT ?
        """
        rows = self.db.execute_select(sql, (member_id, limit))
        return [HealthIndicator.from_dict(row) for row in rows]

    def get_abnormal_indicators(
        self, member_id: Optional[int] = None, limit: int = 20
    ) -> List[HealthIndicator]:
        sql = """
            SELECT * FROM health_indicators 
            WHERE is_abnormal = 1
        """
        params = []
        if member_id:
            sql += " AND member_id = ?"
            params.append(member_id)
        sql += " ORDER BY measure_date DESC LIMIT ?"
        params.append(limit)
        rows = self.db.execute_select(sql, tuple(params))
        return [HealthIndicator.from_dict(row) for row in rows]


class MedicationRecordDAO(BaseDAO):
    def add(self, record: MedicationRecord) -> int:
        data = record.to_dict()
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = list(data.values())
        sql = f"INSERT INTO medication_records ({columns}) VALUES ({placeholders})"
        return self.db.execute_query(sql, tuple(values))

    def update(self, record: MedicationRecord) -> bool:
        if not record.id:
            return False
        data = record.to_dict()
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        values = list(data.values()) + [record.id]
        sql = f"UPDATE medication_records SET {set_clause} WHERE id = ?"
        self.db.execute_query(sql, tuple(values))
        return True

    def delete(self, record_id: int) -> bool:
        sql = "DELETE FROM medication_records WHERE id = ?"
        self.db.execute_query(sql, (record_id,))
        return True

    def get_by_id(self, record_id: int) -> Optional[MedicationRecord]:
        sql = "SELECT * FROM medication_records WHERE id = ?"
        data = self.db.execute_select_one(sql, (record_id,))
        return MedicationRecord.from_dict(data) if data else None

    def get_by_member_id(self, member_id: int, active_only: bool = True) -> List[MedicationRecord]:
        sql = "SELECT * FROM medication_records WHERE member_id = ?"
        params = [member_id]
        if active_only:
            sql += " AND is_active = 1"
        sql += " ORDER BY start_date DESC"
        rows = self.db.execute_select(sql, tuple(params))
        return [MedicationRecord.from_dict(row) for row in rows]


class ReminderDAO(BaseDAO):
    def add(self, reminder: Reminder) -> int:
        data = reminder.to_dict()
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = list(data.values())
        sql = f"INSERT INTO reminders ({columns}) VALUES ({placeholders})"
        return self.db.execute_query(sql, tuple(values))

    def update(self, reminder: Reminder) -> bool:
        if not reminder.id:
            return False
        data = reminder.to_dict()
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        values = list(data.values()) + [reminder.id]
        sql = f"UPDATE reminders SET {set_clause} WHERE id = ?"
        self.db.execute_query(sql, tuple(values))
        return True

    def delete(self, reminder_id: int) -> bool:
        sql = "DELETE FROM reminders WHERE id = ?"
        self.db.execute_query(sql, (reminder_id,))
        return True

    def get_by_id(self, reminder_id: int) -> Optional[Reminder]:
        sql = "SELECT * FROM reminders WHERE id = ?"
        data = self.db.execute_select_one(sql, (reminder_id,))
        return Reminder.from_dict(data) if data else None

    def get_all(self, include_completed: bool = False) -> List[Reminder]:
        sql = "SELECT * FROM reminders"
        if not include_completed:
            sql += " WHERE is_completed = 0"
        sql += " ORDER BY reminder_time ASC"
        rows = self.db.execute_select(sql)
        return [Reminder.from_dict(row) for row in rows]

    def get_by_member_id(self, member_id: int, include_completed: bool = False) -> List[Reminder]:
        sql = "SELECT * FROM reminders WHERE member_id = ?"
        params = [member_id]
        if not include_completed:
            sql += " AND is_completed = 0"
        sql += " ORDER BY reminder_time ASC"
        rows = self.db.execute_select(sql, tuple(params))
        return [Reminder.from_dict(row) for row in rows]

    def get_upcoming(self, hours: int = 24) -> List[Reminder]:
        now = datetime.now()
        end_time = now + timedelta(hours=hours)
        sql = """
            SELECT * FROM reminders 
            WHERE is_enabled = 1 AND is_completed = 0
              AND reminder_time BETWEEN ? AND ?
            ORDER BY reminder_time ASC
        """
        rows = self.db.execute_select(
            sql, (now.strftime("%Y-%m-%d %H:%M:%S"), end_time.strftime("%Y-%m-%d %H:%M:%S"))
        )
        return [Reminder.from_dict(row) for row in rows]

    def mark_completed(self, reminder_id: int) -> bool:
        sql = "UPDATE reminders SET is_completed = 1 WHERE id = ?"
        self.db.execute_query(sql, (reminder_id,))
        return True


class VisitRecordDAO(BaseDAO):
    def add(self, record: VisitRecord) -> int:
        data = record.to_dict()
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        values = list(data.values())
        sql = f"INSERT INTO visit_records ({columns}) VALUES ({placeholders})"
        return self.db.execute_query(sql, tuple(values))

    def update(self, record: VisitRecord) -> bool:
        if not record.id:
            return False
        data = record.to_dict()
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        values = list(data.values()) + [record.id]
        sql = f"UPDATE visit_records SET {set_clause} WHERE id = ?"
        self.db.execute_query(sql, tuple(values))
        return True

    def delete(self, record_id: int) -> bool:
        sql = "DELETE FROM visit_records WHERE id = ?"
        self.db.execute_query(sql, (record_id,))
        return True

    def get_by_id(self, record_id: int) -> Optional[VisitRecord]:
        sql = "SELECT * FROM visit_records WHERE id = ?"
        data = self.db.execute_select_one(sql, (record_id,))
        return VisitRecord.from_dict(data) if data else None

    def get_by_member_id(self, member_id: int) -> List[VisitRecord]:
        sql = "SELECT * FROM visit_records WHERE member_id = ? ORDER BY visit_date DESC"
        rows = self.db.execute_select(sql, (member_id,))
        return [VisitRecord.from_dict(row) for row in rows]

    def search(self, keyword: str, member_id: Optional[int] = None) -> List[VisitRecord]:
        sql = """
            SELECT * FROM visit_records 
            WHERE (hospital LIKE ? OR department LIKE ? OR diagnosis LIKE ? 
                   OR symptoms LIKE ? OR visit_date LIKE ?)
        """
        params = [f"%{keyword}%"] * 5
        if member_id:
            sql += " AND member_id = ?"
            params.append(member_id)
        sql += " ORDER BY visit_date DESC"
        rows = self.db.execute_select(sql, tuple(params))
        return [VisitRecord.from_dict(row) for row in rows]
