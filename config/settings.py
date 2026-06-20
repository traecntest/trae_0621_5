import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "yikang.db"
ASSETS_DIR = BASE_DIR / "assets"

ENCRYPTION_KEY_FILE = DATA_DIR / ".encryption_key"

DB_ENCRYPTION_ENABLED = True

OCR_ENGINE = "paddleocr"
OCR_LANG = "ch"

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 800
WINDOW_TITLE = "颐康管家 - 家庭健康管理系统"

COLORS = {
    "primary": "#2196F3",
    "secondary": "#4CAF50",
    "accent": "#FF9800",
    "danger": "#F44336",
    "bg_main": "#F5F7FA",
    "bg_sidebar": "#2C3E50",
    "text_primary": "#333333",
    "text_secondary": "#666666",
    "border": "#E0E0E0",
}

FONT_FAMILY = "Microsoft YaHei"
APP_FONT_FAMILY = "Microsoft YaHei"
APP_FONT_SIZE = 10

MEDICAL_INDICATORS = {
    "blood_routine": [
        {"name": "白细胞计数", "unit": "×10⁹/L", "range": "4.0-10.0", "code": "WBC"},
        {"name": "红细胞计数", "unit": "×10¹²/L", "range": "4.0-5.5", "code": "RBC"},
        {"name": "血红蛋白", "unit": "g/L", "range": "120-160", "code": "HGB"},
        {"name": "血小板计数", "unit": "×10⁹/L", "range": "100-300", "code": "PLT"},
        {"name": "淋巴细胞比率", "unit": "%", "range": "20-40", "code": "LYM%"},
        {"name": "中性粒细胞比率", "unit": "%", "range": "50-70", "code": "NEU%"},
    ],
    "urine_routine": [
        {"name": "尿蛋白", "unit": "", "range": "阴性", "code": "PRO"},
        {"name": "尿糖", "unit": "", "range": "阴性", "code": "GLU"},
        {"name": "尿红细胞", "unit": "个/HP", "range": "0-3", "code": "ERY"},
        {"name": "尿白细胞", "unit": "个/HP", "range": "0-5", "code": "LEU"},
    ],
    "blood_chemistry": [
        {"name": "空腹血糖", "unit": "mmol/L", "range": "3.9-6.1", "code": "GLU"},
        {"name": "总胆固醇", "unit": "mmol/L", "range": "<5.2", "code": "TC"},
        {"name": "甘油三酯", "unit": "mmol/L", "range": "<1.7", "code": "TG"},
        {"name": "高密度脂蛋白", "unit": "mmol/L", "range": ">1.0", "code": "HDL"},
        {"name": "低密度脂蛋白", "unit": "mmol/L", "range": "<3.4", "code": "LDL"},
        {"name": "谷丙转氨酶", "unit": "U/L", "range": "0-40", "code": "ALT"},
        {"name": "谷草转氨酶", "unit": "U/L", "range": "0-40", "code": "AST"},
        {"name": "肌酐", "unit": "μmol/L", "range": "44-133", "code": "CRE"},
        {"name": "尿素氮", "unit": "mmol/L", "range": "2.9-8.2", "code": "BUN"},
        {"name": "尿酸", "unit": "μmol/L", "range": "150-420", "code": "UA"},
    ],
    "vital_signs": [
        {"name": "收缩压", "unit": "mmHg", "range": "90-140", "code": "SBP"},
        {"name": "舒张压", "unit": "mmHg", "range": "60-90", "code": "DBP"},
        {"name": "心率", "unit": "次/分", "range": "60-100", "code": "HR"},
        {"name": "体温", "unit": "℃", "range": "36.0-37.2", "code": "TEMP"},
        {"name": "身高", "unit": "cm", "range": "", "code": "HEIGHT"},
        {"name": "体重", "unit": "kg", "range": "", "code": "WEIGHT"},
    ],
}

REMINDER_TYPES = {
    "medication": "服药提醒",
    "follow_up": "复诊提醒",
    "checkup": "体检提醒",
    "vaccination": "疫苗提醒",
    "other": "其他提醒",
}

REPEAT_INTERVALS = {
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

FAMILY_RELATIONS = [
    "本人", "配偶", "父亲", "母亲", "儿子", "女儿",
    "兄弟", "姐妹", "祖父", "祖母", "外祖父", "外祖母",
]
