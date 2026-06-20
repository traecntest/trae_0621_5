from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QTreeWidget, QTreeWidgetItem,
    QTabWidget, QTableWidget, QTableWidgetItem, QPushButton,
    QLineEdit, QLabel, QFormLayout, QGroupBox, QTextEdit, QDialog,
    QComboBox, QDateEdit, QDialogButtonBox, QMessageBox, QMenu,
    QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QAction, QIcon
from config import COLORS, FAMILY_RELATIONS


class MemberDetailDialog(QDialog):
    def __init__(self, member=None, is_edit=False, parent=None):
        super().__init__(parent)
        self.member = member
        self.is_edit = is_edit
        self.setWindowTitle("编辑成员" if is_edit else "添加成员")
        self.setModal(True)
        self.resize(500, 600)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        form_layout = QFormLayout()

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入姓名")
        form_layout.addRow("姓名：", self.name_edit)

        self.relation_combo = QComboBox()
        self.relation_combo.addItems(FAMILY_RELATIONS)
        form_layout.addRow("关系：", self.relation_combo)

        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["男", "女"])
        form_layout.addRow("性别：", self.gender_combo)

        self.birthdate_edit = QDateEdit()
        self.birthdate_edit.setCalendarPopup(True)
        self.birthdate_edit.setDisplayFormat("yyyy-MM-dd")
        self.birthdate_edit.setDate(QDate.currentDate())
        form_layout.addRow("出生日期：", self.birthdate_edit)

        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("请输入联系电话")
        form_layout.addRow("联系电话：", self.phone_edit)

        self.id_card_edit = QLineEdit()
        self.id_card_edit.setPlaceholderText("请输入身份证号")
        form_layout.addRow("身份证号：", self.id_card_edit)

        self.blood_type_combo = QComboBox()
        self.blood_type_combo.addItems(["A型", "B型", "AB型", "O型", "未知"])
        form_layout.addRow("血型：", self.blood_type_combo)

        layout.addLayout(form_layout)

        self.allergies_group = QGroupBox("过敏史")
        allergies_layout = QVBoxLayout(self.allergies_group)
        self.allergies_edit = QTextEdit()
        self.allergies_edit.setPlaceholderText("请输入过敏史，如：青霉素、花粉等")
        self.allergies_edit.setFixedHeight(80)
        allergies_layout.addWidget(self.allergies_edit)
        layout.addWidget(self.allergies_group)

        self.chronic_group = QGroupBox("慢病史")
        chronic_layout = QVBoxLayout(self.chronic_group)
        self.chronic_edit = QTextEdit()
        self.chronic_edit.setPlaceholderText("请输入慢病史，如：高血压、糖尿病等")
        self.chronic_edit.setFixedHeight(80)
        chronic_layout.addWidget(self.chronic_edit)
        layout.addWidget(self.chronic_group)

        self.notes_group = QGroupBox("备注")
        notes_layout = QVBoxLayout(self.notes_group)
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("请输入其他备注信息")
        self.notes_edit.setFixedHeight(80)
        notes_layout.addWidget(self.notes_edit)
        layout.addWidget(self.notes_group)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        if self.member and self.is_edit:
            self._fill_data()

    def _fill_data(self):
        self.name_edit.setText(self.member.get("name", ""))
        relation = self.member.get("relation", "")
        index = self.relation_combo.findText(relation)
        if index >= 0:
            self.relation_combo.setCurrentIndex(index)
        gender = self.member.get("gender", "")
        index = self.gender_combo.findText(gender)
        if index >= 0:
            self.gender_combo.setCurrentIndex(index)
        birthdate = self.member.get("birthdate", "")
        if birthdate:
            self.birthdate_edit.setDate(QDate.fromString(birthdate, "yyyy-MM-dd"))
        self.phone_edit.setText(self.member.get("phone", ""))
        self.id_card_edit.setText(self.member.get("id_card", ""))
        blood_type = self.member.get("blood_type", "未知")
        index = self.blood_type_combo.findText(blood_type)
        if index >= 0:
            self.blood_type_combo.setCurrentIndex(index)
        self.allergies_edit.setPlainText(self.member.get("allergies", ""))
        self.chronic_edit.setPlainText(self.member.get("chronic_diseases", ""))
        self.notes_edit.setPlainText(self.member.get("notes", ""))

    def get_data(self):
        return {
            "name": self.name_edit.text().strip(),
            "relation": self.relation_combo.currentText(),
            "gender": self.gender_combo.currentText(),
            "birthdate": self.birthdate_edit.date().toString("yyyy-MM-dd"),
            "phone": self.phone_edit.text().strip(),
            "id_card": self.id_card_edit.text().strip(),
            "blood_type": self.blood_type_combo.currentText(),
            "allergies": self.allergies_edit.toPlainText().strip(),
            "chronic_diseases": self.chronic_edit.toPlainText().strip(),
            "notes": self.notes_edit.toPlainText().strip()
        }

    def accept(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "提示", "请输入姓名")
            return
        super().accept()


class ArchivesPage(QWidget):
    member_selected = Signal(object)
    add_member_clicked = Signal()
    edit_member_clicked = Signal(object)
    delete_member_clicked = Signal(object)
    import_report_clicked = Signal(object)
    report_double_clicked = Signal(object)
    add_visit_clicked = Signal(object)
    add_medication_clicked = Signal(object)
    search_text_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_member = None
        self.reports = []
        self.visits = []
        self.medications = []
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        self._init_toolbar(main_layout)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        main_layout.addWidget(splitter)

        self._init_tree_panel(splitter)
        self._init_content_panel(splitter)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)

    def _init_toolbar(self, parent_layout):
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setSpacing(8)

        self.add_member_btn = QPushButton("添加成员")
        self.add_member_btn.setObjectName("primaryButton")
        self.add_member_btn.clicked.connect(self.add_member_clicked.emit)
        toolbar_layout.addWidget(self.add_member_btn)

        self.edit_member_btn = QPushButton("编辑成员")
        self.edit_member_btn.setObjectName("secondaryButton")
        self.edit_member_btn.clicked.connect(self._on_edit_member)
        toolbar_layout.addWidget(self.edit_member_btn)

        self.delete_member_btn = QPushButton("删除成员")
        self.delete_member_btn.setObjectName("dangerButton")
        self.delete_member_btn.clicked.connect(self._on_delete_member)
        toolbar_layout.addWidget(self.delete_member_btn)

        toolbar_layout.addSpacing(20)

        self.import_report_btn = QPushButton("导入报告")
        self.import_report_btn.setObjectName("accentButton")
        self.import_report_btn.clicked.connect(self._on_import_report)
        toolbar_layout.addWidget(self.import_report_btn)

        self.add_visit_btn = QPushButton("添加就诊记录")
        self.add_visit_btn.setObjectName("secondaryButton")
        self.add_visit_btn.clicked.connect(self._on_add_visit)
        toolbar_layout.addWidget(self.add_visit_btn)

        self.add_medication_btn = QPushButton("添加用药记录")
        self.add_medication_btn.setObjectName("secondaryButton")
        self.add_medication_btn.clicked.connect(self._on_add_medication)
        toolbar_layout.addWidget(self.add_medication_btn)

        toolbar_layout.addStretch()

        toolbar_layout.addWidget(QLabel("搜索："))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索报告、就诊记录、用药记录...")
        self.search_edit.setFixedWidth(250)
        self.search_edit.textChanged.connect(self.search_text_changed.emit)
        toolbar_layout.addWidget(self.search_edit)

        parent_layout.addLayout(toolbar_layout)

    def _init_tree_panel(self, parent):
        tree_container = QWidget()
        tree_layout = QVBoxLayout(tree_container)
        tree_layout.setContentsMargins(0, 0, 0, 0)

        title_label = QLabel("家族成员")
        title_label.setObjectName("sectionTitle")
        tree_layout.addWidget(title_label)

        self.family_tree = QTreeWidget()
        self.family_tree.setHeaderLabels(["成员"])
        self.family_tree.setRootIsDecorated(True)
        self.family_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.family_tree.customContextMenuRequested.connect(self._show_tree_context_menu)
        self.family_tree.itemSelectionChanged.connect(self._on_tree_selection_changed)
        self.family_tree.itemDoubleClicked.connect(self._on_tree_item_double_clicked)
        tree_layout.addWidget(self.family_tree)

        parent.addWidget(tree_container)

    def _init_content_panel(self, parent):
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.tab_widget = QTabWidget()
        content_layout.addWidget(self.tab_widget)

        self._init_basic_info_tab()
        self._init_reports_tab()
        self._init_visits_tab()
        self._init_medications_tab()

        parent.addWidget(content_container)

    def _init_basic_info_tab(self):
        self.basic_info_tab = QWidget()
        layout = QVBoxLayout(self.basic_info_tab)

        self.name_label = QLabel("请选择成员")
        self.name_label.setObjectName("sectionTitle")
        self.name_label.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['primary']};")
        layout.addWidget(self.name_label)

        info_group = QGroupBox("基本资料")
        info_layout = QFormLayout(info_group)

        self.relation_label = QLabel("-")
        info_layout.addRow("与本人关系：", self.relation_label)

        self.gender_label = QLabel("-")
        info_layout.addRow("性别：", self.gender_label)

        self.birthdate_label = QLabel("-")
        info_layout.addRow("出生日期：", self.birthdate_label)

        self.phone_label = QLabel("-")
        info_layout.addRow("联系电话：", self.phone_label)

        self.id_card_label = QLabel("-")
        info_layout.addRow("身份证号：", self.id_card_label)

        self.blood_type_label = QLabel("-")
        info_layout.addRow("血型：", self.blood_type_label)

        layout.addWidget(info_group)

        allergies_group = QGroupBox("过敏史")
        allergies_layout = QVBoxLayout(allergies_group)
        self.allergies_label = QLabel("-")
        self.allergies_label.setWordWrap(True)
        allergies_layout.addWidget(self.allergies_label)
        layout.addWidget(allergies_group)

        chronic_group = QGroupBox("慢病史")
        chronic_layout = QVBoxLayout(chronic_group)
        self.chronic_label = QLabel("-")
        self.chronic_label.setWordWrap(True)
        chronic_layout.addWidget(self.chronic_label)
        layout.addWidget(chronic_group)

        notes_group = QGroupBox("备注")
        notes_layout = QVBoxLayout(notes_group)
        self.notes_label = QLabel("-")
        self.notes_label.setWordWrap(True)
        notes_layout.addWidget(self.notes_label)
        layout.addWidget(notes_group)

        layout.addStretch()

        self.tab_widget.addTab(self.basic_info_tab, "基本信息")

    def _init_reports_tab(self):
        self.reports_tab = QWidget()
        layout = QVBoxLayout(self.reports_tab)

        self.reports_table = QTableWidget()
        self.reports_table.setColumnCount(5)
        self.reports_table.setHorizontalHeaderLabels(["日期", "类型", "医院", "诊断", "操作"])
        self.reports_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.reports_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.reports_table.verticalHeader().setVisible(False)
        self.reports_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.reports_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.reports_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.reports_table.setSortingEnabled(True)
        self.reports_table.setAlternatingRowColors(True)
        self.reports_table.cellDoubleClicked.connect(self._on_report_double_clicked)
        layout.addWidget(self.reports_table)

        self.tab_widget.addTab(self.reports_tab, "体检报告")

    def _init_visits_tab(self):
        self.visits_tab = QWidget()
        layout = QVBoxLayout(self.visits_tab)

        self.visits_table = QTableWidget()
        self.visits_table.setColumnCount(5)
        self.visits_table.setHorizontalHeaderLabels(["日期", "医院", "科室", "诊断", "下次复诊"])
        self.visits_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.visits_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.visits_table.verticalHeader().setVisible(False)
        self.visits_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.visits_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.visits_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.visits_table.setSortingEnabled(True)
        self.visits_table.setAlternatingRowColors(True)
        layout.addWidget(self.visits_table)

        self.tab_widget.addTab(self.visits_tab, "就诊记录")

    def _init_medications_tab(self):
        self.medications_tab = QWidget()
        layout = QVBoxLayout(self.medications_tab)

        self.medications_table = QTableWidget()
        self.medications_table.setColumnCount(5)
        self.medications_table.setHorizontalHeaderLabels(["药品名称", "剂量", "频率", "开始日期", "状态"])
        self.medications_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.medications_table.verticalHeader().setVisible(False)
        self.medications_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.medications_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.medications_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.medications_table.setSortingEnabled(True)
        self.medications_table.setAlternatingRowColors(True)
        layout.addWidget(self.medications_table)

        self.tab_widget.addTab(self.medications_tab, "用药记录")

    def set_family_tree(self, members_list):
        self.family_tree.clear()
        for member in members_list:
            item = QTreeWidgetItem(self.family_tree)
            item.setText(0, f"{member.get('name', '')} ({member.get('relation', '')})")
            item.setData(0, Qt.UserRole, member)
            self.family_tree.addTopLevelItem(item)
        if self.family_tree.topLevelItemCount() > 0:
            self.family_tree.setCurrentItem(self.family_tree.topLevelItem(0))

    def select_member_by_id(self, member_id: int):
        for i in range(self.family_tree.topLevelItemCount()):
            item = self.family_tree.topLevelItem(i)
            member_data = item.data(0, Qt.UserRole)
            if member_data and member_data.get("id") == member_id:
                self.family_tree.setCurrentItem(item)
                break

    def set_current_member(self, member):
        self.current_member = member
        if member:
            self.name_label.setText(member.get("name", ""))
            self.relation_label.setText(member.get("relation", "-"))
            self.gender_label.setText(member.get("gender", "-"))
            self.birthdate_label.setText(member.get("birthdate", "-"))
            self.phone_label.setText(member.get("phone", "-"))
            self.id_card_label.setText(member.get("id_card", "-"))
            self.blood_type_label.setText(member.get("blood_type", "-"))
            self.allergies_label.setText(member.get("allergies", "-") or "-")
            self.chronic_label.setText(member.get("chronic_diseases", "-") or "-")
            self.notes_label.setText(member.get("notes", "-") or "-")

            self.edit_member_btn.setEnabled(True)
            self.delete_member_btn.setEnabled(True)
            self.import_report_btn.setEnabled(True)
            self.add_visit_btn.setEnabled(True)
            self.add_medication_btn.setEnabled(True)
        else:
            self.name_label.setText("请选择成员")
            self.relation_label.setText("-")
            self.gender_label.setText("-")
            self.birthdate_label.setText("-")
            self.phone_label.setText("-")
            self.id_card_label.setText("-")
            self.blood_type_label.setText("-")
            self.allergies_label.setText("-")
            self.chronic_label.setText("-")
            self.notes_label.setText("-")

            self.edit_member_btn.setEnabled(False)
            self.delete_member_btn.setEnabled(False)
            self.import_report_btn.setEnabled(False)
            self.add_visit_btn.setEnabled(False)
            self.add_medication_btn.setEnabled(False)

    def set_reports(self, reports_list):
        self.reports = reports_list if reports_list else []
        self.reports_table.setSortingEnabled(False)
        self.reports_table.setRowCount(len(self.reports))
        for row, report in enumerate(self.reports):
            item_date = QTableWidgetItem(report.get("report_date", ""))
            item_date.setData(Qt.UserRole, report)
            self.reports_table.setItem(row, 0, item_date)
            self.reports_table.setItem(row, 1, QTableWidgetItem(report.get("report_type", "")))
            self.reports_table.setItem(row, 2, QTableWidgetItem(report.get("hospital", "")))
            self.reports_table.setItem(row, 3, QTableWidgetItem(report.get("diagnosis", "")))
            view_btn = QPushButton("查看详情")
            view_btn.setObjectName("primaryButton")
            view_btn.setFixedHeight(28)
            view_btn.clicked.connect(lambda _, r=report: self.report_double_clicked.emit(r))
            self.reports_table.setCellWidget(row, 4, view_btn)
        self.reports_table.setSortingEnabled(True)

    def set_visits(self, visits_list):
        self.visits = visits_list if visits_list else []
        self.visits_table.setSortingEnabled(False)
        self.visits_table.setRowCount(len(self.visits))
        for row, visit in enumerate(self.visits):
            item_date = QTableWidgetItem(visit.get("visit_date", ""))
            item_date.setData(Qt.UserRole, visit)
            self.visits_table.setItem(row, 0, item_date)
            self.visits_table.setItem(row, 1, QTableWidgetItem(visit.get("hospital", "")))
            self.visits_table.setItem(row, 2, QTableWidgetItem(visit.get("department", "")))
            self.visits_table.setItem(row, 3, QTableWidgetItem(visit.get("diagnosis", "")))
            self.visits_table.setItem(row, 4, QTableWidgetItem(visit.get("next_visit", "")))
        self.visits_table.setSortingEnabled(True)

    def set_medications(self, medications_list):
        self.medications = medications_list if medications_list else []
        self.medications_table.setSortingEnabled(False)
        self.medications_table.setRowCount(len(self.medications))
        for row, med in enumerate(self.medications):
            item_name = QTableWidgetItem(med.get("drug_name", ""))
            item_name.setData(Qt.UserRole, med)
            self.medications_table.setItem(row, 0, item_name)
            self.medications_table.setItem(row, 1, QTableWidgetItem(med.get("dosage", "")))
            self.medications_table.setItem(row, 2, QTableWidgetItem(med.get("frequency", "")))
            self.medications_table.setItem(row, 3, QTableWidgetItem(med.get("start_date", "")))
            status_item = QTableWidgetItem(med.get("status", "进行中"))
            if med.get("status") == "已停用":
                status_item.setForeground(Qt.gray)
            else:
                status_item.setForeground(Qt.darkGreen)
            self.medications_table.setItem(row, 4, status_item)
        self.medications_table.setSortingEnabled(True)

    def show_member_detail_dialog(self, member=None, is_edit=False):
        dialog = MemberDetailDialog(member, is_edit, self)
        if dialog.exec() == QDialog.Accepted:
            return dialog.get_data()
        return None

    def _on_tree_selection_changed(self):
        current_item = self.family_tree.currentItem()
        if current_item:
            member = current_item.data(0, Qt.UserRole)
            self.set_current_member(member)
            self.member_selected.emit(member)

    def _on_tree_item_double_clicked(self, item, column):
        member = item.data(0, Qt.UserRole)
        if member:
            self.edit_member_clicked.emit(member)

    def _show_tree_context_menu(self, pos):
        item = self.family_tree.itemAt(pos)
        menu = QMenu(self)

        add_action = QAction("添加成员", self)
        add_action.triggered.connect(self.add_member_clicked.emit)
        menu.addAction(add_action)

        if item:
            member = item.data(0, Qt.UserRole)
            edit_action = QAction("编辑", self)
            edit_action.triggered.connect(lambda: self.edit_member_clicked.emit(member))
            menu.addAction(edit_action)

            delete_action = QAction("删除", self)
            delete_action.triggered.connect(lambda: self.delete_member_clicked.emit(member))
            menu.addAction(delete_action)

        menu.exec(self.family_tree.mapToGlobal(pos))

    def _on_edit_member(self):
        if self.current_member:
            self.edit_member_clicked.emit(self.current_member)

    def _on_delete_member(self):
        if self.current_member:
            reply = QMessageBox.question(
                self, "确认删除",
                f"确定要删除成员 '{self.current_member.get('name', '')}' 吗？\n删除后相关数据将无法恢复。",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.delete_member_clicked.emit(self.current_member)

    def _on_import_report(self):
        if self.current_member:
            self.import_report_clicked.emit(self.current_member)

    def _on_report_double_clicked(self, row, column):
        if column != 4:
            item = self.reports_table.item(row, 0)
            if item:
                report = item.data(Qt.UserRole)
                if report:
                    self.report_double_clicked.emit(report)

    def _on_add_visit(self):
        if self.current_member:
            self.add_visit_clicked.emit(self.current_member)

    def _on_add_medication(self):
        if self.current_member:
            self.add_medication_clicked.emit(self.current_member)
