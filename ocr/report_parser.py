import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging
from config import MEDICAL_INDICATORS
from model.models import HealthIndicator
from utils.helpers import parse_numeric_value, check_value_abnormal, clean_text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportParser:
    def __init__(self):
        self.indicator_mappings = self._build_indicator_mappings()

    def _build_indicator_mappings(self) -> Dict[str, Dict[str, Any]]:
        mappings = {}
        for category, indicators in MEDICAL_INDICATORS.items():
            for ind in indicators:
                for key in [ind["name"], ind["code"]]:
                    if key:
                        mappings[key.lower()] = {
                            "category": category,
                            "code": ind["code"],
                            "name": ind["name"],
                            "unit": ind["unit"],
                            "reference_range": ind["range"]
                        }
        return mappings

    def parse_ocr_results(self, ocr_results: List[Dict[str, Any]], 
                          member_id: int, report_id: Optional[int] = None,
                          measure_date: Optional[str] = None) -> List[HealthIndicator]:
        text_lines = [r["text"] for r in ocr_results]
        full_text = "\n".join(text_lines)

        extracted_date = self._extract_date(full_text)
        if not measure_date:
            measure_date = extracted_date or datetime.now().strftime("%Y-%m-%d")

        extracted_hospital = self._extract_hospital(full_text)
        extracted_department = self._extract_department(full_text)

        indicators = []
        for line in text_lines:
            parsed_indicators = self._parse_line(line, member_id, report_id, measure_date)
            indicators.extend(parsed_indicators)

        indicators = self._deduplicate_indicators(indicators)
        return indicators, {
            "hospital": extracted_hospital,
            "department": extracted_department,
            "report_date": measure_date
        }

    def _parse_line(self, line: str, member_id: int, 
                    report_id: Optional[int], measure_date: str) -> List[HealthIndicator]:
        line = clean_text(line)
        if not line:
            return []

        indicators = []

        for keyword, info in self.indicator_mappings.items():
            if keyword in line.lower():
                value, unit, ref_range = self._extract_value_from_line(line, info)
                if value:
                    is_abnormal = check_value_abnormal(value, ref_range or info["reference_range"])
                    indicator = HealthIndicator(
                        report_id=report_id,
                        member_id=member_id,
                        indicator_category=info["category"],
                        indicator_code=info["code"],
                        indicator_name=info["name"],
                        value=value,
                        unit=unit or info["unit"],
                        reference_range=ref_range or info["reference_range"],
                        is_abnormal=is_abnormal,
                        measure_date=measure_date
                    )
                    indicators.append(indicator)
                    break

        return indicators

    def _extract_value_from_line(self, line: str, ind_info: Dict[str, Any]) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        patterns = [
            r"[:：]\s*([\d.+-]+(?:\.\d+)?)\s*(?:[×xX]?10[^/\s]*\/[^，,。\s]+|\S+)?\s*(?:参|考|范|围)[：:]\s*([^\n，,。]+)",
            r"[:：]\s*([\d.+-]+(?:\.\d+)?)\s*(?:[×xX]?10[^/\s]*\/[^，,。\s]+|\S+)?\s*\(([^)]+)\)",
            r"[:：]\s*([\d.+-]+(?:\.\d+)?)\s*(?:[×xX]?10[^/\s]*\/[^，,。\s]+|\S+)?\s*\[([^\]]+)\]",
            r"[:：]\s*([\d.+-]+(?:\.\d+)?)\s*([×xX]?10[^/\s]*\/[^，,。\s]+|[a-zA-Z/%]+)",
            r"[:：]\s*([\d.+-]+(?:\.\d+)?)",
            r"([\d.+-]+(?:\.\d+)?)\s*(?:[×xX]?10[^/\s]*\/[^，,。\s]+|\S+)?\s*\(([^)]+)\)",
        ]

        for pattern in patterns:
            match = re.search(pattern, line)
            if match:
                value = match.group(1)
                unit = match.group(2) if len(match.groups()) > 1 and match.group(2) else None
                ref_range = match.group(3) if len(match.groups()) > 2 and match.group(3) else None

                if unit and re.match(r"^[\d.+-]+$", unit):
                    ref_range = unit
                    unit = None

                return value, unit, ref_range

        match = re.search(r"[:：]\s*(阴性|阳性|正常|异常|\+|\-|\+\+|\+\+\+)", line)
        if match:
            return match.group(1), None, None

        return None, None, None

    def _extract_date(self, text: str) -> Optional[str]:
        date_patterns = [
            r"(?:报告|检验|检查|体检)日期[：:]\s*(\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}日?)",
            r"送检日期[：:]\s*(\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}日?)",
            r"(\d{4}[-/.]\d{1,2}[-/.]\d{1,2})",
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                date_str = match.group(1)
                date_str = re.sub(r"[年月]", "-", date_str)
                date_str = re.sub(r"日", "", date_str)
                try:
                    dt = datetime.strptime(date_str, "%Y-%m-%d")
                    return dt.strftime("%Y-%m-%d")
                except:
                    try:
                        dt = datetime.strptime(date_str, "%Y-%m-%d")
                        return dt.strftime("%Y-%m-%d")
                    except:
                        pass
        return None

    def _extract_hospital(self, text: str) -> str:
        patterns = [
            r"医院名称[：:]\s*([^\n]+)",
            r"([^\n]+医院)",
            r"([^\n]+体检中心)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return clean_text(match.group(1))
        return ""

    def _extract_department(self, text: str) -> str:
        patterns = [
            r"科别[：:]\s*([^\n]+)",
            r"科室[：:]\s*([^\n]+)",
            r"送检科室[：:]\s*([^\n]+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return clean_text(match.group(1))
        return ""

    def _deduplicate_indicators(self, indicators: List[HealthIndicator]) -> List[HealthIndicator]:
        seen = {}
        for ind in indicators:
            key = (ind.indicator_code, ind.measure_date)
            if key not in seen:
                seen[key] = ind
            else:
                if ind.is_abnormal and not seen[key].is_abnormal:
                    seen[key] = ind
        return list(seen.values())

    def parse_text(self, text: str, member_id: int, 
                   report_id: Optional[int] = None,
                   measure_date: Optional[str] = None) -> List[HealthIndicator]:
        lines = text.split('\n')
        ocr_results = [{"text": line} for line in lines if line.strip()]
        return self.parse_ocr_results(ocr_results, member_id, report_id, measure_date)

    def identify_report_type(self, text: str) -> str:
        text_lower = text.lower()
        if "血常规" in text_lower or "血常規" in text_lower:
            return "血常规"
        elif "尿常规" in text_lower or "尿常規" in text_lower:
            return "尿常规"
        elif "生化" in text_lower or "肝功能" in text_lower or "肾功能" in text_lower:
            return "生化检验"
        elif "体检" in text_lower or "健康检查" in text_lower:
            return "体检报告"
        elif "心电图" in text_lower:
            return "心电图"
        elif "CT" in text_lower or "磁共振" in text_lower or "MRI" in text_lower:
            return "影像报告"
        elif "病历" in text_lower or "门诊" in text_lower or "住院" in text_lower:
            return "病历记录"
        return "其他报告"
