import re
import os
from datetime import datetime, date
from typing import Optional, Tuple, List, Dict, Any
from pathlib import Path
import base64
from io import BytesIO
from PIL import Image


def parse_date(date_str: str) -> Optional[datetime]:
    formats = [
        "%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d",
        "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S",
        "%Y年%m月%d日", "%Y年%m月%d日 %H:%M",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except (ValueError, AttributeError):
            continue
    return None


def format_date(dt: Optional[datetime], fmt: str = "%Y-%m-%d") -> str:
    if dt is None:
        return ""
    if isinstance(dt, str):
        parsed = parse_date(dt)
        return parsed.strftime(fmt) if parsed else dt
    return dt.strftime(fmt)


def parse_numeric_value(value_str: str) -> Optional[float]:
    if value_str is None:
        return None
    value_str = str(value_str).strip()
    match = re.search(r"-?\d+\.?\d*", value_str)
    if match:
        try:
            return float(match.group())
        except (ValueError, TypeError):
            return None
    return None


def check_value_abnormal(value: str, reference_range: str) -> int:
    val = parse_numeric_value(value)
    if val is None or not reference_range:
        return 0

    ref = reference_range.strip()

    match = re.match(r"([<>]=?\s*([\d.]+))", ref)
    if match:
        op, num = match.group(1), float(match.group(2))
        if ">=" in op:
            return 0 if val >= num else 1
        elif ">" in op:
            return 0 if val > num else 1
        elif "<=" in op:
            return 0 if val <= num else 1
        elif "<" in op:
            return 0 if val < num else 1

    match = re.match(r"([\d.]+)\s*[-~至]\s*([\d.]+)", ref)
    if match:
        low = float(match.group(1))
        high = float(match.group(2))
        return 0 if low <= val <= high else 1

    if ref in ["阴性", "正常", "阴性(-)", "-"]:
        return 0 if value in ["阴性", "正常", "阴性(-)", "-"] else 1

    return 0


def get_value_status(value: str, reference_range: str) -> Tuple[str, str]:
    val = parse_numeric_value(value)
    if val is None or not reference_range:
        return "normal", "#333333"

    is_abnormal = check_value_abnormal(value, reference_range)
    if not is_abnormal:
        return "normal", "#4CAF50"

    ref = reference_range.strip()
    match = re.match(r"([\d.]+)\s*[-~至]\s*([\d.]+)", ref)
    if match:
        low = float(match.group(1))
        high = float(match.group(2))
        if val < low:
            return "low", "#2196F3"
        elif val > high:
            return "high", "#F44336"

    return "abnormal", "#F44336"


def image_to_base64(image_path: str, max_size: Tuple[int, int] = (200, 200)) -> Optional[str]:
    try:
        with Image.open(image_path) as img:
            img.thumbnail(max_size)
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception:
        return None


def bytes_to_base64(data: bytes, max_size: Tuple[int, int] = (200, 200)) -> Optional[str]:
    try:
        with Image.open(BytesIO(data)) as img:
            img.thumbnail(max_size)
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception:
        return None


def get_file_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()


def is_image_file(file_path: str) -> bool:
    ext = get_file_extension(file_path)
    return ext in [".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff", ".webp"]


def is_pdf_file(file_path: str) -> bool:
    return get_file_extension(file_path) == ".pdf"


def read_file_bytes(file_path: str) -> Optional[bytes]:
    try:
        with open(file_path, "rb") as f:
            return f.read()
    except Exception:
        return None


def save_file_bytes(file_path: str, data: bytes) -> bool:
    try:
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "wb") as f:
            f.write(data)
        return True
    except Exception:
        return False


def calculate_age(birth_date: str) -> Optional[int]:
    birth = parse_date(birth_date)
    if birth is None:
        return None
    today = datetime.now()
    return today.year - birth.year - (
        (today.month, today.day) < (birth.month, birth.day)
    )


def calculate_bmi(height: float, weight: float) -> Optional[float]:
    if height <= 0 or weight <= 0:
        return None
    height_m = height / 100
    return round(weight / (height_m * height_m), 2)


def get_bmi_status(bmi: float) -> Tuple[str, str]:
    if bmi is None:
        return "未知", "#999999"
    if bmi < 18.5:
        return "偏瘦", "#2196F3"
    elif bmi < 24:
        return "正常", "#4CAF50"
    elif bmi < 28:
        return "偏胖", "#FF9800"
    else:
        return "肥胖", "#F44336"


def generate_id() -> str:
    return datetime.now().strftime("%Y%m%d%H%M%S")


def clean_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def fuzzy_match(text: str, keyword: str) -> bool:
    if not text or not keyword:
        return False
    return keyword.lower() in text.lower()


def format_number(num: Optional[float], decimal_places: int = 2) -> str:
    if num is None:
        return "-"
    try:
        return f"{num:.{decimal_places}f}"
    except (ValueError, TypeError):
        return str(num)


def get_weekday(date_str: str) -> str:
    dt = parse_date(date_str)
    if dt is None:
        return ""
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    return weekdays[dt.weekday()]


def parse_datetime(datetime_str: str) -> Optional[datetime]:
    formats = [
        "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S",
        "%Y-%m-%d %H:%M", "%Y/%m/%d %H:%M",
        "%Y-%m-%d", "%Y/%m/%d",
        "%Y年%m月%d日 %H:%M:%S", "%Y年%m月%d日 %H:%M",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(datetime_str.strip(), fmt)
        except (ValueError, AttributeError):
            continue
    return None


def format_datetime(dt: Optional[datetime], fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    if dt is None:
        return ""
    if isinstance(dt, str):
        parsed = parse_datetime(dt)
        return parsed.strftime(fmt) if parsed else dt
    return dt.strftime(fmt)
