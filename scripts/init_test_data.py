import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime, timedelta
from model.database import Database
from model.dao import *
from model.models import *
from config.settings import DB_PATH


def init_test_data(force_reset: bool = False):
    print("正在初始化测试数据...")

    if DB_PATH.exists():
        print(f"数据库已存在: {DB_PATH}")
        if force_reset:
            os.remove(DB_PATH)
            print("已删除旧数据库")
        else:
            response = input("是否删除并重新创建？(y/n): ")
            if response.lower() == 'y':
                os.remove(DB_PATH)
                print("已删除旧数据库")
            else:
                print("已取消")
                return

    db = Database()

    member_dao = FamilyMemberDAO()
    report_dao = MedicalReportDAO()
    indicator_dao = HealthIndicatorDAO()
    reminder_dao = ReminderDAO()
    visit_dao = VisitRecordDAO()
    medication_dao = MedicationRecordDAO()

    print("\n1. 创建家庭成员...")
    test_members = [
        FamilyMember(
            name="张大爷", relation="父亲", gender="男", birth_date="1955-03-15",
            phone="13800138001", id_card="110101195503150001",
            blood_type="A型", height=172.0, weight=68.0,
            allergies="青霉素", chronic_diseases="高血压、糖尿病",
            notes="定期监测血压血糖"
        ),
        FamilyMember(
            name="李奶奶", relation="母亲", gender="女", birth_date="1958-07-22",
            phone="13800138002", id_card="110101195807220002",
            blood_type="B型", height=160.0, weight=55.0,
            allergies="花粉", chronic_diseases="心脏病",
            notes="避免剧烈运动"
        ),
        FamilyMember(
            name="张小军", relation="本人", gender="男", birth_date="1985-11-08",
            phone="13800138003", id_card="110101198511080003",
            blood_type="A型", height=175.0, weight=70.0,
            allergies="", chronic_diseases="",
            notes="经常运动"
        ),
        FamilyMember(
            name="王小花", relation="配偶", gender="女", birth_date="1987-04-30",
            phone="13800138004", id_card="110101198704300004",
            blood_type="O型", height=165.0, weight=52.0,
            allergies="海鲜", chronic_diseases="",
            notes="素食爱好者"
        ),
    ]

    member_ids = []
    for member in test_members:
        mid = member_dao.add(member)
        member_ids.append(mid)
        print(f"  ✓ 已创建: {member.name} (ID: {mid})")

    members = member_dao.get_all()

    print("\n2. 创建体检报告和健康指标...")
    today = datetime.now()

    for member_idx, member in enumerate(members):
        for report_month in range(5):
            report_date = (today - timedelta(days=30 * report_month + member_idx)).strftime("%Y-%m-%d")

            base_values = {
                0: {"wbc": 7.5, "rbc": 4.6, "hgb": 142, "glu": 7.2, "tc": 5.8, "tg": 2.1, "sbp": 145, "dbp": 92, "hr": 78},
                1: {"wbc": 6.8, "rbc": 4.3, "hgb": 135, "glu": 5.8, "tc": 5.2, "tg": 1.9, "sbp": 130, "dbp": 85, "hr": 75},
                2: {"wbc": 6.2, "rbc": 5.0, "hgb": 155, "glu": 5.2, "tc": 4.3, "tg": 1.2, "sbp": 118, "dbp": 78, "hr": 68},
                3: {"wbc": 5.9, "rbc": 4.7, "hgb": 138, "glu": 5.0, "tc": 4.1, "tg": 1.0, "sbp": 112, "dbp": 72, "hr": 65},
            }

            bv = base_values.get(member_idx, base_values[2])
            variation = (report_month - 2) * 0.1

            report = MedicalReport(
                member_id=member.id,
                report_type="体检报告",
                report_date=report_date,
                hospital="XX市人民医院",
                department="体检中心",
                doctor="王医生",
                diagnosis="常规体检",
                conclusion="无明显异常" if member_idx >= 2 else "血压偏高，建议定期监测",
                is_ocr_processed=1,
            )
            report_id = report_dao.add(report)

            indicators = [
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_routine",
                    indicator_code="WBC", indicator_name="白细胞计数",
                    value=f"{bv['wbc'] + variation:.1f}", unit="×10⁹/L",
                    reference_range="4.0-10.0", is_abnormal=0, measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_routine",
                    indicator_code="RBC", indicator_name="红细胞计数",
                    value=f"{bv['rbc'] + variation * 0.5:.1f}", unit="×10¹²/L",
                    reference_range="4.0-5.5", is_abnormal=0, measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_routine",
                    indicator_code="HGB", indicator_name="血红蛋白",
                    value=f"{bv['hgb'] + variation * 3:.0f}", unit="g/L",
                    reference_range="120-160", is_abnormal=0, measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_routine",
                    indicator_code="PLT", indicator_name="血小板计数",
                    value="220", unit="×10⁹/L",
                    reference_range="100-300", is_abnormal=0, measure_date=report_date),

                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_chemistry",
                    indicator_code="GLU", indicator_name="空腹血糖",
                    value=f"{bv['glu'] + variation:.1f}", unit="mmol/L",
                    reference_range="3.9-6.1", is_abnormal=1 if bv['glu'] + variation > 6.1 else 0,
                    measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_chemistry",
                    indicator_code="TC", indicator_name="总胆固醇",
                    value=f"{bv['tc'] + variation:.1f}", unit="mmol/L",
                    reference_range="<5.2", is_abnormal=1 if bv['tc'] + variation >= 5.2 else 0,
                    measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_chemistry",
                    indicator_code="TG", indicator_name="甘油三酯",
                    value=f"{bv['tg'] + variation:.1f}", unit="mmol/L",
                    reference_range="<1.7", is_abnormal=1 if bv['tg'] + variation >= 1.7 else 0,
                    measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_chemistry",
                    indicator_code="ALT", indicator_name="谷丙转氨酶",
                    value="25", unit="U/L",
                    reference_range="0-40", is_abnormal=0, measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="blood_chemistry",
                    indicator_code="CRE", indicator_name="肌酐",
                    value="78", unit="μmol/L",
                    reference_range="44-133", is_abnormal=0, measure_date=report_date),

                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="vital_signs",
                    indicator_code="SBP", indicator_name="收缩压",
                    value=f"{bv['sbp'] + variation * 5:.0f}", unit="mmHg",
                    reference_range="90-140", is_abnormal=1 if bv['sbp'] + variation * 5 > 140 else 0,
                    measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="vital_signs",
                    indicator_code="DBP", indicator_name="舒张压",
                    value=f"{bv['dbp'] + variation * 3:.0f}", unit="mmHg",
                    reference_range="60-90", is_abnormal=1 if bv['dbp'] + variation * 3 > 90 else 0,
                    measure_date=report_date),
                HealthIndicator(report_id=report_id, member_id=member.id, indicator_category="vital_signs",
                    indicator_code="HR", indicator_name="心率",
                    value=f"{bv['hr']:.0f}", unit="次/分",
                    reference_range="60-100", is_abnormal=0, measure_date=report_date),
            ]

            for ind in indicators:
                indicator_dao.add(ind)

            print(f"  ✓ {member.name} - {report_date} 报告已创建")

    print("\n3. 创建就诊记录...")
    visits = [
        VisitRecord(member_id=1, visit_date=(today - timedelta(days=15)).strftime("%Y-%m-%d"),
                    hospital="XX市人民医院", department="心内科", doctor="李主任",
                    diagnosis="高血压", symptoms="头晕、头痛", prescription="调整用药", notes="继续观察"),
        VisitRecord(member_id=1, visit_date=(today - timedelta(days=45)).strftime("%Y-%m-%d"),
                    hospital="XX市人民医院", department="内分泌科", doctor="王医生",
                    diagnosis="2型糖尿病", symptoms="多饮、多尿", prescription="口服降糖药", notes="控制饮食"),
        VisitRecord(member_id=2, visit_date=(today - timedelta(days=60)).strftime("%Y-%m-%d"),
                    hospital="XX市人民医院", department="心内科", doctor="李主任",
                    diagnosis="冠心病", symptoms="胸闷、气短", prescription="药物治疗", notes="定期复查"),
    ]
    for visit in visits:
        vid = visit_dao.add(visit)
        print(f"  ✓ 就诊记录已创建 (ID: {vid})")

    print("\n4. 创建用药记录...")
    medications = [
        MedicationRecord(member_id=1, drug_name="硝苯地平缓释片", dosage="10mg", frequency="每日2次",
                        start_date=(today - timedelta(days=90)).strftime("%Y-%m-%d"),
                        notes="降压药，早晚各1片"),
        MedicationRecord(member_id=1, drug_name="二甲双胍", dosage="0.5g", frequency="每日3次",
                        start_date=(today - timedelta(days=45)).strftime("%Y-%m-%d"),
                        notes="降糖药，饭后服用"),
        MedicationRecord(member_id=2, drug_name="阿司匹林肠溶片", dosage="100mg", frequency="每日1次",
                        start_date=(today - timedelta(days=60)).strftime("%Y-%m-%d"),
                        notes="预防血栓，早餐后服用"),
    ]
    for med in medications:
        mid = medication_dao.add(med)
        print(f"  ✓ 用药记录已创建 (ID: {mid})")

    print("\n5. 创建提醒...")
    reminders = [
        Reminder(member_id=1, reminder_type="medication", title="服用降压药",
                description="硝苯地平缓释片 10mg，早晚各1片",
                reminder_time=(today + timedelta(hours=1)).strftime("%Y-%m-%d 08:00:00"),
                repeat_interval="daily", is_enabled=1, is_completed=0),
        Reminder(member_id=1, reminder_type="medication", title="服用降糖药",
                description="二甲双胍 0.5g，饭后服用",
                reminder_time=(today + timedelta(hours=2)).strftime("%Y-%m-%d 12:00:00"),
                repeat_interval="every_8_hours", is_enabled=1, is_completed=0),
        Reminder(member_id=2, reminder_type="medication", title="服用阿司匹林",
                description="阿司匹林 100mg，早餐后服用",
                reminder_time=(today + timedelta(hours=6)).strftime("%Y-%m-%d 14:00:00"),
                repeat_interval="daily", is_enabled=1, is_completed=0),
        Reminder(member_id=1, reminder_type="follow_up", title="医院复诊",
                description="心内科复查血压和心电图",
                reminder_time=(today + timedelta(days=1)).strftime("%Y-%m-%d 09:00:00"),
                repeat_interval="once", is_enabled=1, is_completed=0),
        Reminder(member_id=3, reminder_type="vaccination", title="流感疫苗接种",
                description="社区卫生服务中心",
                reminder_time=(today + timedelta(days=2)).strftime("%Y-%m-%d 10:00:00"),
                repeat_interval="once", is_enabled=1, is_completed=0),
        Reminder(member_id=4, reminder_type="checkup", title="年度体检",
                description="XX市人民医院体检中心",
                reminder_time=(today + timedelta(days=4)).strftime("%Y-%m-%d 08:30:00"),
                repeat_interval="once", is_enabled=1, is_completed=0),
        Reminder(member_id=2, reminder_type="follow_up", title="测量血糖",
                description="每日午餐后测量血糖并记录",
                reminder_time=(today + timedelta(hours=4)).strftime("%Y-%m-%d 14:00:00"),
                repeat_interval="daily", is_enabled=1, is_completed=0),
    ]
    for rem in reminders:
        rid = reminder_dao.add(rem)
        print(f"  ✓ 提醒已创建: {rem.title} (ID: {rid})")

    db.close()
    print("\n✓ 测试数据初始化完成！")
    print(f"  - 家庭成员: {len(members)} 人")
    print(f"  - 体检报告: {len(members) * 5} 份")
    print(f"  - 健康指标: {len(members) * 5 * 12} 条")
    print(f"  - 就诊记录: {len(visits)} 条")
    print(f"  - 用药记录: {len(medications)} 条")
    print(f"  - 提醒: {len(reminders)} 条")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="初始化颐康管家测试数据")
    parser.add_argument("--force", action="store_true", help="强制重置数据库，不询问")
    args = parser.parse_args()
    init_test_data(force_reset=args.force)
