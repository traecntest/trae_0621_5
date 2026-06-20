import re
from typing import Optional, Tuple, List
from datetime import datetime
from .helpers import parse_date


def validate_name(name: str) -> Tuple[bool, str]:
    if not name or not name.strip():
        return False, "姓名不能为空"
    if len(name.strip()) > 50:
        return False, "姓名长度不能超过50个字符"
    return True, ""


def validate_date(date_str: str, field_name: str = "日期") -> Tuple[bool, str]:
    if not date_str or not date_str.strip():
        return False, f"{field_name}不能为空"
    dt = parse_date(date_str)
    if dt is None:
        return False, f"{field_name}格式不正确，请使用YYYY-MM-DD格式"
    if dt > datetime.now():
        return False, f"{field_name}不能晚于当前日期"
    return True, ""


def validate_future_date(date_str: str, field_name: str = "日期") -> Tuple[bool, str]:
    if not date_str or not date_str.strip():
        return False, f"{field_name}不能为空"
    dt = parse_date(date_str)
    if dt is None:
        return False, f"{field_name}格式不正确，请使用YYYY-MM-DD格式"
    return True, ""


def validate_numeric(value: str, field_name: str = "数值", 
                     min_val: Optional[float] = None, 
                     max_val: Optional[float] = None) -> Tuple[bool, str]:
    if value is None or str(value).strip() == "":
        return False, f"{field_name}不能为空"
    try:
        num = float(str(value).strip())
    except (ValueError, TypeError):
        return False, f"{field_name}必须是有效的数字"
    if min_val is not None and num < min_val:
        return False, f"{field_name}不能小于{min_val}"
    if max_val is not None and num > max_val:
        return False, f"{field_name}不能大于{max_val}"
    return True, ""


def validate_phone(phone: str) -> Tuple[bool, str]:
    if not phone or not phone.strip():
        return True, ""
    phone = phone.strip()
    pattern = r"^1[3-9]\d{9}$"
    if re.match(pattern, phone):
        return True, ""
    return False, "手机号码格式不正确"


def validate_email(email: str) -> Tuple[bool, str]:
    if not email or not email.strip():
        return True, ""
    email = email.strip()
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if re.match(pattern, email):
        return True, ""
    return False, "邮箱地址格式不正确"


def validate_id_card(id_card: str) -> Tuple[bool, str]:
    if not id_card or not id_card.strip():
        return True, ""
    id_card = id_card.strip()
    if len(id_card) not in [15, 18]:
        return False, "身份证号长度不正确"
    if len(id_card) == 18:
        pattern = r"^[1-9]\d{5}(19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$"
        if not re.match(pattern, id_card):
            return False, "身份证号格式不正确"
    return True, ""


def validate_blood_type(blood_type: str) -> Tuple[bool, str]:
    if not blood_type or not blood_type.strip():
        return True, ""
    valid_types = ["A", "B", "AB", "O", "A+", "B+", "AB+", "O+", "A-", "B-", "AB-", "O-"]
    if blood_type.strip().upper() in valid_types:
        return True, ""
    return False, f"血型必须是以下之一: {', '.join(valid_types)}"


def validate_gender(gender: str) -> Tuple[bool, str]:
    if not gender or not gender.strip():
        return True, ""
    valid_genders = ["男", "女", "未知"]
    if gender.strip() in valid_genders:
        return True, ""
    return False, f"性别必须是以下之一: {', '.join(valid_genders)}"


def validate_relation(relation: str) -> Tuple[bool, str]:
    if not relation or not relation.strip():
        return False, "亲属关系不能为空"
    from config import FAMILY_RELATIONS
    if relation.strip() in FAMILY_RELATIONS:
        return True, ""
    return False, f"亲属关系必须是以下之一: {', '.join(FAMILY_RELATIONS)}"


def validate_reminder_time(reminder_time: str) -> Tuple[bool, str]:
    if not reminder_time or not reminder_time.strip():
        return False, "提醒时间不能为空"
    formats = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"]
    dt = None
    for fmt in formats:
        try:
            dt = datetime.strptime(reminder_time.strip(), fmt)
            break
        except ValueError:
            continue
    if dt is None:
        return False, "提醒时间格式不正确，请使用YYYY-MM-DD HH:MM:SS格式"
    return True, ""


def validate_indicator_value(value: str, reference_range: str) -> Tuple[bool, str]:
    if value is None or str(value).strip() == "":
        return False, "指标值不能为空"
    return True, ""


def validate_file_path(file_path: str, allowed_extensions: Optional[List[str]] = None) -> Tuple[bool, str]:
    import os
    if not file_path or not file_path.strip():
        return False, "文件路径不能为空"
    if not os.path.exists(file_path):
        return False, "文件不存在"
    if allowed_extensions:
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in allowed_extensions:
            return False, f"文件格式不正确，支持的格式: {', '.join(allowed_extensions)}"
    return True, ""


def validate_required(value: str, field_name: str) -> Tuple[bool, str]:
    if value is None or str(value).strip() == "":
        return False, f"{field_name}不能为空"
    return True, ""


def validate_length(value: str, field_name: str, min_len: int = 0, max_len: int = 1000) -> Tuple[bool, str]:
    if value is None:
        value = ""
    value_len = len(str(value).strip())
    if value_len < min_len:
        return False, f"{field_name}长度不能少于{min_len}个字符"
    if value_len > max_len:
        return False, f"{field_name}长度不能超过{max_len}个字符"
    return True, ""


def validate_choice(value: str, choices: List[str], field_name: str) -> Tuple[bool, str]:
    if value is None or str(value).strip() == "":
        return False, f"{field_name}不能为空"
    if str(value).strip() not in choices:
        return False, f"{field_name}必须是以下之一: {', '.join(choices)}"
    return True, ""
