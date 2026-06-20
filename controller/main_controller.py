from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from PySide6.QtWidgets import QMessageBox, QProgressDialog
from PySide6.QtCore import Qt
from view.main_window import MainWindow
from model.database import Database
from model.dao import *
from model.models import *
from ocr.ocr_engine import OCREngine
from ocr.report_parser import ReportParser
from reminder.reminder_manager import ReminderManager
from .archives_controller import ArchivesController
from .analysis_controller import AnalysisController
from .reminder_controller import ReminderController
from utils.helpers import read_file_bytes


class MainController:
    def __init__(self, view: MainWindow):
        self.current_member_id: int = 1
        self.view: MainWindow = view
        self.db: Database = Database()
        self.archives_controller: ArchivesController = None
        self.analysis_controller: AnalysisController = None
        self.reminder_controller: ReminderController = None
        self.ocr_engine: OCREngine = OCREngine()
        self.report_parser: ReportParser = ReportParser()
        self.reminder_manager: ReminderManager = ReminderManager()
        self._member_dao = FamilyMemberDAO()
        self._report_dao = MedicalReportDAO()
        self._indicator_dao = HealthIndicatorDAO()
        self._reminder_dao = ReminderDAO()

        self._initialize_controllers()
        self._connect_signals()
        self._initialize_data()
        self.load_all_data()

    def _initialize_controllers(self):
        self.archives_controller = ArchivesController(
            self.view.archives_page
        )
        self.analysis_controller = AnalysisController(
            self.view.analysis_page
        )
        self.reminder_controller = ReminderController(
            self.view.reminder_page, reminder_manager=self.reminder_manager
        )

    def _connect_signals(self):
        self.view.page_changed.connect(self.on_page_changed)
        self.view.current_member_changed.connect(self.on_member_changed)
        self.view.search_triggered.connect(self.on_search_triggered)
        self.view.file_dropped.connect(self.on_file_dropped)

    def _initialize_data(self):
        members = self._member_dao.get_all()
        if not members:
            test_members = [
                FamilyMember(name="张大爷", relation="父亲", gender="男", birth_date="1955-03-15", blood_type="A型", height=172.0, weight=68.0, allergies="青霉素", chronic_diseases="高血压、糖尿病"),
                FamilyMember(name="李奶奶", relation="母亲", gender="女", birth_date="1958-07-22", blood_type="B型", height=160.0, weight=55.0, allergies="花粉", chronic_diseases="心脏病"),
                FamilyMember(name="张小军", relation="本人", gender="男", birth_date="1985-11-08", blood_type="A型", height=175.0, weight=70.0, allergies="", chronic_diseases=""),
                FamilyMember(name="王小花", relation="配偶", gender="女", birth_date="1987-04-30", blood_type="O型", height=165.0, weight="52.0", allergies="海鲜", chronic_diseases=""),
            ]
            for member in test_members:
                self._member_dao.add(member)

            members = self._member_dao.get_all()

            today = datetime.now()
            test_reports = []
            for i in range(5):
                report_date = (today - timedelta(days=30 * i)).strftime("%Y-%m-%d")
                for member in members:
                    test_reports.append(MedicalReport(
                        member_id=member.id,
                        report_type="体检报告",
                        report_date=report_date,
                        hospital="XX市人民医院",
                        department="体检中心",
                        doctor="王医生",
                        diagnosis="常规体检",
                        conclusion="无明显异常",
                        is_ocr_processed=1,
                    ))

            for report in test_reports:
                report_id = self._report_dao.add(report)
                test_indicators = [
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="blood_routine", indicator_code="WBC", indicator_name="白细胞计数", value="6.5", unit="×10⁹/L", reference_range="4.0-10.0", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="blood_routine", indicator_code="RBC", indicator_name="红细胞计数", value="4.8", unit="×10¹²/L", reference_range="4.0-5.5", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="blood_routine", indicator_code="HGB", indicator_name="血红蛋白", value="145", unit="g/L", reference_range="120-160", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="blood_chemistry", indicator_code="GLU", indicator_name="空腹血糖", value="5.6", unit="mmol/L", reference_range="3.9-6.1", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="blood_chemistry", indicator_code="TC", indicator_name="总胆固醇", value="4.8", unit="mmol/L", reference_range="<5.2", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="blood_chemistry", indicator_code="TG", indicator_name="甘油三酯", value="1.5", unit="mmol/L", reference_range="<1.7", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="vital_signs", indicator_code="SBP", indicator_name="收缩压", value="125", unit="mmHg", reference_range="90-140", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="vital_signs", indicator_code="DBP", indicator_name="舒张压", value="82", unit="mmHg", reference_range="60-90", is_abnormal=0, measure_date=report.report_date),
                    HealthIndicator(report_id=report_id, member_id=report.member_id, indicator_category="vital_signs", indicator_code="HR", indicator_name="心率", value="72", unit="次/分", reference_range="60-100", is_abnormal=0, measure_date=report.report_date),
                ]
                for indicator in test_indicators:
                    self._indicator_dao.add(indicator)

            test_reminders = [
                Reminder(member_id=1, reminder_type="medication", title="服用降压药", description="每日早餐后服用", reminder_time=(today + timedelta(hours=1)).strftime("%Y-%m-%d 08:00:00"), repeat_interval="daily", is_enabled=1, is_completed=0),
                Reminder(member_id=2, reminder_type="follow_up", title="测量血糖", description="每日午餐后测量血糖", reminder_time=(today + timedelta(hours=6)).strftime("%Y-%m-%d 14:00:00"), repeat_interval="daily", is_enabled=1, is_completed=0),
                Reminder(member_id=1, reminder_type="checkup", title="医院复诊", description="心内科复查", reminder_time=(today + timedelta(days=1)).strftime("%Y-%m-%d 09:00:00"), repeat_interval="once", is_enabled=1, is_completed=0),
                Reminder(member_id=3, reminder_type="vaccination", title="疫苗接种", description="流感疫苗", reminder_time=(today + timedelta(days=2)).strftime("%Y-%m-%d 10:00:00"), repeat_interval="once", is_enabled=1, is_completed=0),
                Reminder(member_id=4, reminder_type="checkup", title="年度体检", description="年度健康体检", reminder_time=(today + timedelta(days=4)).strftime("%Y-%m-%d 08:30:00"), repeat_interval="once", is_enabled=1, is_completed=0),
            ]
            for reminder in test_reminders:
                self.reminder_manager.add_reminder(reminder)

        self.refresh_member_combo()

    def on_page_changed(self, index: int):
        if index == 1:
            self.archives_controller.refresh()
        elif index == 2:
            self.analysis_controller.refresh()
        elif index == 3:
            self.reminder_controller.refresh()

    def on_member_changed(self, member_id: int):
        self.current_member_id = member_id
        self.archives_controller.set_current_member(member_id)
        self.analysis_controller.set_current_member(member_id)
        self.reminder_controller.set_current_member(member_id)
        self.show_status_message(f"已切换成员，ID: {member_id}")

    def on_search_triggered(self, keyword: str):
        self.show_status_message(f"搜索: {keyword}", 5000)

    def on_file_dropped(self, file_paths: list):
        if not file_paths:
            return

        if not self.current_member_id:
            QMessageBox.warning(self.view, "提示", "请先选择成员")
            return

        progress = QProgressDialog("正在处理文件...", "取消", 0, len(file_paths), self.view)
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)

        success_count = 0
        for i, file_path in enumerate(file_paths):
            if progress.wasCanceled():
                break
            progress.setValue(i)
            progress.setLabelText(f"正在处理: {file_path}")
            if self._process_ocr_file(file_path):
                success_count += 1

        progress.setValue(len(file_paths))

        if success_count > 0:
            self.show_status_message(f"成功处理 {success_count}/{len(file_paths)} 个文件", 5000)
            self.archives_controller.refresh()
            self.analysis_controller.refresh()
        else:
            self.show_status_message("文件处理失败", 5000)

    def _process_ocr_file(self, file_path: str) -> bool:
        try:
            file_data = read_file_bytes(file_path)
            if not file_data:
                return False

            ocr_results = self.ocr_engine.recognize(file_path)
            if not ocr_results:
                QMessageBox.warning(self.view, "提示", f"无法识别文件内容: {file_path}")
                return False

            indicators, report_info = self.report_parser.parse_ocr_results(
                ocr_results, self.current_member_id
            )

            ocr_text = "\n".join([r["text"] for r in ocr_results])
            report_type = self.report_parser.identify_report_type(ocr_text)

            report = MedicalReport(
                member_id=self.current_member_id,
                report_type=report_type,
                report_date=report_info.get("report_date", datetime.now().strftime("%Y-%m-%d")),
                hospital=report_info.get("hospital", ""),
                department=report_info.get("department", ""),
                file_path=file_path,
                file_data=file_data,
                is_ocr_processed=1,
                indicators=indicators,
            )

            report_id = self._report_dao.add(report)
            return True

        except Exception as e:
            QMessageBox.warning(self.view, "错误", f"处理文件失败: {str(e)}")
            return False

    def load_all_data(self):
        self.archives_controller.load_all_data()
        self.analysis_controller.load_all_data()
        self.reminder_controller.load_all_data()
        self.refresh_member_combo()
        self._load_dashboard_data()

    def refresh_member_combo(self):
        members = self._member_dao.get_all()
        member_list = [(m.name, m.id) for m in members]
        self.view.update_members(member_list)
        if members and self.current_member_id:
            self.view.set_current_member(self.current_member_id)

    def _load_dashboard_data(self):
        members = self._member_dao.get_all()
        reports = self._report_dao.get_by_member_id(self.current_member_id) if self.current_member_id else []
        abnormal_indicators = self._indicator_dao.get_abnormal_indicators(self.current_member_id, limit=10)
        reminders = self.reminder_manager.get_upcoming_reminders(24)

        member_count = len(members)
        report_count = len(reports)
        abnormal_count = len(abnormal_indicators)
        reminder_count = len(reminders)

        self.view.dashboard_page.set_overview_stats({
            "member_count": member_count,
            "report_count": report_count,
            "abnormal_count": abnormal_count,
            "reminder_count": reminder_count,
        })

        health_score = self._calculate_health_score(self.current_member_id)
        status = self._get_health_status(health_score)
        self.view.dashboard_page.set_health_score(health_score, status)

        abnormal_list = []
        for ind in abnormal_indicators:
            member = self._member_dao.get_by_id(ind.member_id)
            member_name = member.name if member else ""
            abnormal_list.append({
                "member_name": member_name,
                "name": ind.indicator_name,
                "value": ind.value,
                "ref_range": ind.reference_range,
                "date": ind.measure_date,
            })
        self.view.dashboard_page.set_abnormal_indicators(abnormal_list)

        self._load_dashboard_charts()

    def _calculate_health_score(self, member_id: int) -> int:
        if not member_id:
            return 0

        abnormal = self._indicator_dao.get_abnormal_indicators(member_id, limit=20)
        if not abnormal:
            return 90

        total = len(abnormal)
        critical = sum(1 for ind in abnormal if ind.is_abnormal == 1)
        score = max(0, 100 - critical * 10 - (total - critical) * 5)
        return min(100, max(0, score))

    def _get_health_status(self, score: int) -> str:
        if score >= 80:
            return "健康状况良好"
        elif score >= 60:
            return "需要关注"
        else:
            return "健康警告"

    def _load_dashboard_charts(self):
        if not self.current_member_id:
            return

        sbp_indicators = self._indicator_dao.get_by_member_and_indicator(
            self.current_member_id, "SBP", "vital_signs"
        )
        dbp_indicators = self._indicator_dao.get_by_member_and_indicator(
            self.current_member_id, "DBP", "vital_signs"
        )
        glu_indicators = self._indicator_dao.get_by_member_and_indicator(
            self.current_member_id, "GLU", "blood_chemistry"
        )

        dates = sorted(set([ind.measure_date for ind in sbp_indicators + dbp_indicators + glu_indicators]))

        sbp_map = {ind.measure_date: ind.numeric_value for ind in sbp_indicators}
        dbp_map = {ind.measure_date: ind.numeric_value for ind in dbp_indicators}
        glu_map = {ind.measure_date: ind.numeric_value for ind in glu_indicators}

        sbp_data = [sbp_map.get(d) for d in dates]
        dbp_data = [dbp_map.get(d) for d in dates]
        glu_data = [glu_map.get(d) for d in dates]

        self.view.dashboard_page.update_charts({
            "dates": dates,
            "sbp": sbp_data,
            "dbp": dbp_data,
            "glucose": glu_data,
        })

    def show_status_message(self, message: str, timeout: int = 3000):
        self.view.status_bar.showMessage(message, timeout)

    def close_app(self):
        self.reminder_manager.shutdown()
        self.db.close()
