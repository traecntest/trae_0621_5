from typing import Optional, List, Dict, Any
from datetime import datetime
from PySide6.QtWidgets import QMessageBox, QFileDialog, QDialog, QFormLayout, QLineEdit, QTextEdit, QDateEdit, QComboBox, QDialogButtonBox, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem
from PySide6.QtCore import QDate
from view.archives_page import ArchivesPage, MemberDetailDialog
from model.dao import FamilyMemberDAO, MedicalReportDAO, VisitRecordDAO, MedicationRecordDAO, HealthIndicatorDAO
from model.models import FamilyMember, MedicalReport, VisitRecord, MedicationRecord, HealthIndicator
from ocr.ocr_engine import OCREngine
from ocr.report_parser import ReportParser
from utils.helpers import read_file_bytes, is_image_file, is_pdf_file
from config import FAMILY_RELATIONS, MEDICAL_INDICATORS


class ArchivesController:
    def __init__(self, view: ArchivesPage):
        self.view = view
        self.member_dao = FamilyMemberDAO()
        self.report_dao = MedicalReportDAO()
        self.visit_dao = VisitRecordDAO()
        self.medication_dao = MedicationRecordDAO()
        self.ocr_engine = OCREngine()
        self.report_parser = ReportParser()
        self.current_member: Optional[FamilyMember] = None
        self._connect_signals()
        self.load_family_members()

    def _connect_signals(self):
        self.view.member_selected.connect(self.on_member_selected)
        self.view.add_member_clicked.connect(self.on_add_member)
        self.view.edit_member_clicked.connect(self.on_edit_member)
        self.view.delete_member_clicked.connect(self.on_delete_member)
        self.view.import_report_clicked.connect(self.on_import_report)
        self.view.report_double_clicked.connect(self.on_report_double_clicked)
        self.view.add_visit_clicked.connect(self.on_add_visit)
        self.view.add_medication_clicked.connect(self.on_add_medication)
        self.view.search_text_changed.connect(self.on_search_text_changed)

    def load_family_members(self):
        members = self.member_dao.get_all()
        members_list = []
        for member in members:
            members_list.append({
                "id": member.id,
                "name": member.name,
                "relation": member.relation,
                "gender": member.gender,
                "birthdate": member.birth_date,
                "blood_type": member.blood_type,
                "allergies": member.allergies,
                "chronic_diseases": member.chronic_diseases,
                "phone": "",
                "id_card": "",
                "notes": "",
                "height": member.height,
                "weight": member.weight,
            })
        self.view.set_family_tree(members_list)

    def load_member_data(self, member: FamilyMember):
        if not member or not member.id:
            return

        reports = self.report_dao.get_by_member_id(member.id)
        reports_list = []
        for report in reports:
            reports_list.append({
                "id": report.id,
                "member_id": report.member_id,
                "report_date": report.report_date,
                "report_type": report.report_type,
                "hospital": report.hospital,
                "diagnosis": report.diagnosis,
                "conclusion": report.conclusion,
                "department": report.department,
                "doctor": report.doctor,
                "file_path": report.file_path,
            })
        self.view.set_reports(reports_list)

        visits = self.visit_dao.get_by_member_id(member.id)
        visits_list = []
        for visit in visits:
            visits_list.append({
                "id": visit.id,
                "member_id": visit.member_id,
                "visit_date": visit.visit_date,
                "hospital": visit.hospital,
                "department": visit.department,
                "diagnosis": visit.diagnosis,
                "next_visit": visit.next_visit_date,
                "doctor": visit.doctor,
                "symptoms": visit.symptoms,
                "prescription": visit.prescription,
                "notes": visit.notes,
            })
        self.view.set_visits(visits_list)

        medications = self.medication_dao.get_by_member_id(member.id)
        medications_list = []
        for med in medications:
            medications_list.append({
                "id": med.id,
                "member_id": med.member_id,
                "drug_name": med.drug_name,
                "dosage": med.dosage,
                "frequency": med.frequency,
                "start_date": med.start_date,
                "end_date": med.end_date,
                "notes": med.notes,
                "status": "已停用" if med.is_active == 0 else "进行中",
            })
        self.view.set_medications(medications_list)

    def on_member_selected(self, member_data):
        if not member_data:
            self.current_member = None
            return

        member_id = member_data.get("id")
        if member_id:
            self.current_member = self.member_dao.get_by_id(member_id)
            if self.current_member:
                self.load_member_data(self.current_member)

    def on_add_member(self):
        member_data = self.view.show_member_detail_dialog(None, False)
        if member_data:
            self._save_member(member_data, False)

    def on_edit_member(self, member_data):
        if not member_data:
            return
        edit_data = self.view.show_member_detail_dialog(member_data, True)
        if edit_data:
            self._save_member(edit_data, True)

    def on_delete_member(self, member_data):
        if not member_data or not member_data.get("id"):
            return

        reply = QMessageBox.question(
            self.view, "确认删除",
            f"确定要删除成员 '{member_data.get('name', '')}' 吗？\n删除后相关数据将无法恢复。",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            success = self.member_dao.delete(member_data["id"])
            if success:
                QMessageBox.information(self.view, "提示", "删除成功")
                self.load_family_members()
                self.current_member = None
            else:
                QMessageBox.warning(self.view, "提示", "删除失败")

    def on_import_report(self, member_data):
        if not member_data or not member_data.get("id"):
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self.view,
            "选择体检报告文件",
            "",
            "所有支持的文件 (*.jpg *.jpeg *.png *.bmp *.pdf);;图片文件 (*.jpg *.jpeg *.png *.bmp);;PDF文件 (*.pdf)"
        )
        if file_path:
            self.import_report_from_file(member_data["id"], file_path)

    def on_report_double_clicked(self, report_data):
        if not report_data or not report_data.get("id"):
            return
        report = self.report_dao.get_by_id(report_data["id"])
        if report:
            self._show_report_detail(report)

    def on_add_visit(self, member_data):
        if not member_data or not member_data.get("id"):
            return
        member = self.member_dao.get_by_id(member_data["id"])
        if member:
            self._show_visit_dialog(member)

    def on_add_medication(self, member_data):
        if not member_data or not member_data.get("id"):
            return
        member = self.member_dao.get_by_id(member_data["id"])
        if member:
            self._show_medication_dialog(member)

    def on_search_text_changed(self, keyword: str):
        if not self.current_member or not self.current_member.id:
            return

        keyword = keyword.strip()
        if not keyword:
            self.load_member_data(self.current_member)
            return

        reports = self.report_dao.search(keyword, self.current_member.id)
        reports_list = []
        for report in reports:
            reports_list.append({
                "id": report.id,
                "member_id": report.member_id,
                "report_date": report.report_date,
                "report_type": report.report_type,
                "hospital": report.hospital,
                "diagnosis": report.diagnosis,
                "conclusion": report.conclusion,
            })
        self.view.set_reports(reports_list)

        visits = self.visit_dao.search(keyword, self.current_member.id)
        visits_list = []
        for visit in visits:
            visits_list.append({
                "id": visit.id,
                "member_id": visit.member_id,
                "visit_date": visit.visit_date,
                "hospital": visit.hospital,
                "department": visit.department,
                "diagnosis": visit.diagnosis,
                "next_visit": visit.next_visit_date,
            })
        self.view.set_visits(visits_list)

        all_meds = self.medication_dao.get_by_member_id(self.current_member.id, active_only=False)
        filtered_meds = []
        for med in all_meds:
            if (keyword in med.drug_name or
                keyword in med.dosage or
                keyword in med.frequency or
                keyword in med.notes):
                filtered_meds.append(med)

        medications_list = []
        for med in filtered_meds:
            medications_list.append({
                "id": med.id,
                "member_id": med.member_id,
                "drug_name": med.drug_name,
                "dosage": med.dosage,
                "frequency": med.frequency,
                "start_date": med.start_date,
                "end_date": med.end_date,
                "notes": med.notes,
                "status": "已停用" if med.is_active == 0 else "进行中",
            })
        self.view.set_medications(medications_list)

    def _save_member(self, member_data, is_edit: bool = False):
        name = member_data.get("name", "").strip()
        if not name:
            QMessageBox.warning(self.view, "提示", "请输入姓名")
            return

        member = FamilyMember(
            name=name,
            relation=member_data.get("relation", ""),
            gender=member_data.get("gender", ""),
            birth_date=member_data.get("birthdate", ""),
            blood_type=member_data.get("blood_type", ""),
            allergies=member_data.get("allergies", ""),
            chronic_diseases=member_data.get("chronic_diseases", ""),
        )

        try:
            if is_edit:
                member.id = member_data.get("id")
                if not member.id:
                    QMessageBox.warning(self.view, "提示", "编辑失败：缺少成员ID")
                    return
                success = self.member_dao.update(member)
                if success:
                    QMessageBox.information(self.view, "提示", "编辑成功")
                else:
                    QMessageBox.warning(self.view, "提示", "编辑失败")
            else:
                new_id = self.member_dao.add(member)
                if new_id:
                    QMessageBox.information(self.view, "提示", "添加成功")
                else:
                    QMessageBox.warning(self.view, "提示", "添加失败")

            self.load_family_members()
        except Exception as e:
            QMessageBox.warning(self.view, "提示", f"保存失败: {str(e)}")

    def _show_report_detail(self, report: MedicalReport):
        dialog = QDialog(self.view)
        dialog.setWindowTitle("报告详情")
        dialog.setModal(True)
        dialog.resize(700, 600)

        layout = QVBoxLayout(dialog)

        info_layout = QFormLayout()
        info_layout.addRow("报告日期：", QLabel(report.report_date))
        info_layout.addRow("报告类型：", QLabel(report.report_type))
        info_layout.addRow("医院：", QLabel(report.hospital))
        info_layout.addRow("科室：", QLabel(report.department))
        info_layout.addRow("医生：", QLabel(report.doctor))
        layout.addLayout(info_layout)

        diagnosis_group = QFormLayout()
        diagnosis_label = QLabel(report.diagnosis)
        diagnosis_label.setWordWrap(True)
        diagnosis_group.addRow("诊断：", diagnosis_label)

        conclusion_label = QLabel(report.conclusion)
        conclusion_label.setWordWrap(True)
        diagnosis_group.addRow("结论：", conclusion_label)
        layout.addLayout(diagnosis_group)

        if report.indicators:
            indicators_group = QVBoxLayout()
            indicators_group.addWidget(QLabel("健康指标："))

            indicators_table = QTableWidget()
            indicators_table.setColumnCount(5)
            indicators_table.setHorizontalHeaderLabels(["指标名称", "结果", "单位", "参考范围", "状态"])
            indicators_table.horizontalHeader().setStretchLastSection(True)
            indicators_table.verticalHeader().setVisible(False)
            indicators_table.setRowCount(len(report.indicators))
            indicators_table.setEditTriggers(QTableWidget.NoEditTriggers)
            indicators_table.setAlternatingRowColors(True)

            from utils.helpers import get_value_status

            for row, ind in enumerate(report.indicators):
                indicators_table.setItem(row, 0, QTableWidgetItem(ind.indicator_name))
                indicators_table.setItem(row, 1, QTableWidgetItem(ind.value))
                indicators_table.setItem(row, 2, QTableWidgetItem(ind.unit))
                indicators_table.setItem(row, 3, QTableWidgetItem(ind.reference_range))

                status_item = QTableWidgetItem()
                status_text, color = get_value_status(ind.value, ind.reference_range)
                status_item.setText("正常" if status_text == "normal" else ("偏低" if status_text == "low" else ("偏高" if status_text == "high" else "异常")))
                from PySide6.QtGui import QBrush, QColor
                status_item.setForeground(QBrush(QColor(color)))
                indicators_table.setItem(row, 4, status_item)

            indicators_group.addWidget(indicators_table)
            layout.addLayout(indicators_group)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)

        dialog.exec()

    def _show_visit_dialog(self, member: FamilyMember, visit: Optional[VisitRecord] = None):
        dialog = QDialog(self.view)
        dialog.setWindowTitle("编辑就诊记录" if visit else "添加就诊记录")
        dialog.setModal(True)
        dialog.resize(500, 550)

        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()

        visit_date_edit = QDateEdit()
        visit_date_edit.setCalendarPopup(True)
        visit_date_edit.setDisplayFormat("yyyy-MM-dd")
        visit_date_edit.setDate(QDate.currentDate())
        form_layout.addRow("就诊日期：", visit_date_edit)

        hospital_edit = QLineEdit()
        hospital_edit.setPlaceholderText("请输入医院名称")
        form_layout.addRow("医院：", hospital_edit)

        department_edit = QLineEdit()
        department_edit.setPlaceholderText("请输入科室")
        form_layout.addRow("科室：", department_edit)

        doctor_edit = QLineEdit()
        doctor_edit.setPlaceholderText("请输入医生姓名")
        form_layout.addRow("医生：", doctor_edit)

        symptoms_edit = QTextEdit()
        symptoms_edit.setPlaceholderText("请输入症状描述")
        symptoms_edit.setFixedHeight(60)
        form_layout.addRow("症状：", symptoms_edit)

        diagnosis_edit = QTextEdit()
        diagnosis_edit.setPlaceholderText("请输入诊断结果")
        diagnosis_edit.setFixedHeight(60)
        form_layout.addRow("诊断：", diagnosis_edit)

        prescription_edit = QTextEdit()
        prescription_edit.setPlaceholderText("请输入处方信息")
        prescription_edit.setFixedHeight(60)
        form_layout.addRow("处方：", prescription_edit)

        next_visit_edit = QDateEdit()
        next_visit_edit.setCalendarPopup(True)
        next_visit_edit.setDisplayFormat("yyyy-MM-dd")
        next_visit_edit.setDate(QDate.currentDate())
        form_layout.addRow("下次复诊：", next_visit_edit)

        notes_edit = QTextEdit()
        notes_edit.setPlaceholderText("请输入备注信息")
        notes_edit.setFixedHeight(60)
        form_layout.addRow("备注：", notes_edit)

        layout.addLayout(form_layout)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if visit:
            visit_date_edit.setDate(QDate.fromString(visit.visit_date, "yyyy-MM-dd"))
            hospital_edit.setText(visit.hospital)
            department_edit.setText(visit.department)
            doctor_edit.setText(visit.doctor)
            symptoms_edit.setPlainText(visit.symptoms)
            diagnosis_edit.setPlainText(visit.diagnosis)
            prescription_edit.setPlainText(visit.prescription)
            if visit.next_visit_date:
                next_visit_edit.setDate(QDate.fromString(visit.next_visit_date, "yyyy-MM-dd"))
            notes_edit.setPlainText(visit.notes)

        if dialog.exec() == QDialog.Accepted:
            visit_record = VisitRecord(
                member_id=member.id,
                visit_date=visit_date_edit.date().toString("yyyy-MM-dd"),
                hospital=hospital_edit.text().strip(),
                department=department_edit.text().strip(),
                doctor=doctor_edit.text().strip(),
                symptoms=symptoms_edit.toPlainText().strip(),
                diagnosis=diagnosis_edit.toPlainText().strip(),
                prescription=prescription_edit.toPlainText().strip(),
                next_visit_date=next_visit_edit.date().toString("yyyy-MM-dd"),
                notes=notes_edit.toPlainText().strip(),
            )

            if visit:
                visit_record.id = visit.id
                success = self.visit_dao.update(visit_record)
                message = "编辑成功" if success else "编辑失败"
            else:
                new_id = self.visit_dao.add(visit_record)
                success = bool(new_id)
                message = "添加成功" if success else "添加失败"

            if success:
                QMessageBox.information(self.view, "提示", message)
                self.load_member_data(member)
            else:
                QMessageBox.warning(self.view, "提示", message)

    def _show_medication_dialog(self, member: FamilyMember, medication: Optional[MedicationRecord] = None):
        dialog = QDialog(self.view)
        dialog.setWindowTitle("编辑用药记录" if medication else "添加用药记录")
        dialog.setModal(True)
        dialog.resize(450, 450)

        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()

        drug_name_edit = QLineEdit()
        drug_name_edit.setPlaceholderText("请输入药品名称")
        form_layout.addRow("药品名称：", drug_name_edit)

        dosage_edit = QLineEdit()
        dosage_edit.setPlaceholderText("请输入剂量，如：每次1片")
        form_layout.addRow("剂量：", dosage_edit)

        frequency_combo = QComboBox()
        frequency_combo.addItems(["每日1次", "每日2次", "每日3次", "每日4次", "隔日1次", "每周1次", "按需服用"])
        form_layout.addRow("频率：", frequency_combo)

        start_date_edit = QDateEdit()
        start_date_edit.setCalendarPopup(True)
        start_date_edit.setDisplayFormat("yyyy-MM-dd")
        start_date_edit.setDate(QDate.currentDate())
        form_layout.addRow("开始日期：", start_date_edit)

        end_date_edit = QDateEdit()
        end_date_edit.setCalendarPopup(True)
        end_date_edit.setDisplayFormat("yyyy-MM-dd")
        end_date_edit.setDate(QDate.currentDate())
        form_layout.addRow("结束日期：", end_date_edit)

        is_active_combo = QComboBox()
        is_active_combo.addItems(["进行中", "已停用"])
        form_layout.addRow("状态：", is_active_combo)

        notes_edit = QTextEdit()
        notes_edit.setPlaceholderText("请输入备注信息")
        notes_edit.setFixedHeight(80)
        form_layout.addRow("备注：", notes_edit)

        layout.addLayout(form_layout)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if medication:
            drug_name_edit.setText(medication.drug_name)
            dosage_edit.setText(medication.dosage)
            index = frequency_combo.findText(medication.frequency)
            if index >= 0:
                frequency_combo.setCurrentIndex(index)
            start_date_edit.setDate(QDate.fromString(medication.start_date, "yyyy-MM-dd"))
            if medication.end_date:
                end_date_edit.setDate(QDate.fromString(medication.end_date, "yyyy-MM-dd"))
            is_active_combo.setCurrentIndex(0 if medication.is_active == 1 else 1)
            notes_edit.setPlainText(medication.notes)

        if dialog.exec() == QDialog.Accepted:
            if not drug_name_edit.text().strip():
                QMessageBox.warning(self.view, "提示", "请输入药品名称")
                return

            med_record = MedicationRecord(
                member_id=member.id,
                drug_name=drug_name_edit.text().strip(),
                dosage=dosage_edit.text().strip(),
                frequency=frequency_combo.currentText(),
                start_date=start_date_edit.date().toString("yyyy-MM-dd"),
                end_date=end_date_edit.date().toString("yyyy-MM-dd"),
                notes=notes_edit.toPlainText().strip(),
                is_active=1 if is_active_combo.currentIndex() == 0 else 0,
            )

            if medication:
                med_record.id = medication.id
                success = self.medication_dao.update(med_record)
                message = "编辑成功" if success else "编辑失败"
            else:
                new_id = self.medication_dao.add(med_record)
                success = bool(new_id)
                message = "添加成功" if success else "添加失败"

            if success:
                QMessageBox.information(self.view, "提示", message)
                self.load_member_data(member)
            else:
                QMessageBox.warning(self.view, "提示", message)

    def import_report_from_file(self, member_id: int, file_path: str):
        if not is_image_file(file_path) and not is_pdf_file(file_path):
            QMessageBox.warning(self.view, "提示", "不支持的文件格式")
            return

        file_data = read_file_bytes(file_path)
        if not file_data:
            QMessageBox.warning(self.view, "提示", "读取文件失败")
            return

        try:
            ocr_results = self.ocr_engine.recognize(file_path)
            ocr_text = self.ocr_engine.recognize_text(file_path)

            indicators, report_info = self.report_parser.parse_ocr_results(
                ocr_results, member_id
            )

            report_type = self.report_parser.identify_report_type(ocr_text)

            report = MedicalReport(
                member_id=member_id,
                report_type=report_type,
                report_date=report_info.get("report_date", datetime.now().strftime("%Y-%m-%d")),
                hospital=report_info.get("hospital", ""),
                department=report_info.get("department", ""),
                doctor="",
                diagnosis="",
                conclusion="",
                file_path=file_path,
                file_data=file_data,
                is_ocr_processed=1,
                indicators=indicators,
            )

            report_id = self.report_dao.add(report)
            if report_id:
                QMessageBox.information(
                    self.view, "提示",
                    f"导入成功！\n识别报告类型：{report_type}\n提取健康指标：{len(indicators)}项"
                )
                if self.current_member and self.current_member.id == member_id:
                    self.load_member_data(self.current_member)
            else:
                QMessageBox.warning(self.view, "提示", "保存报告失败")

        except Exception as e:
            QMessageBox.warning(self.view, "提示", f"导入失败: {str(e)}")

    def refresh(self):
        self.load_family_members()
        if self.current_member:
            member = self.member_dao.get_by_id(self.current_member.id)
            if member:
                self.current_member = member
                self.load_member_data(self.current_member)

    def set_current_member(self, member_id: int):
        member = self.member_dao.get_by_id(member_id)
        if member:
            self.current_member = member
            self.load_member_data(member)
            self.view.select_member_by_id(member_id)

    def load_all_data(self):
        self.load_family_members()
        members = self.member_dao.get_all()
        if members:
            self.current_member = members[0]
            self.load_member_data(self.current_member)
            self.view.select_member_by_id(self.current_member.id)
