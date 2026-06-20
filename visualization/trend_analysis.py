from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from datetime import datetime
from collections import defaultdict
from model.models import HealthIndicator
from utils.helpers import parse_date, check_value_abnormal


class TrendAnalysis:
    @staticmethod
    def calculate_trend(indicators: List[HealthIndicator]) -> Dict[str, Any]:
        if not indicators or len(indicators) < 2:
            return {"trend": "insufficient", "description": "数据不足，无法分析趋势"}

        sorted_indicators = sorted(
            [ind for ind in indicators if ind.numeric_value is not None],
            key=lambda x: parse_date(x.measure_date) or datetime.min
        )

        if len(sorted_indicators) < 2:
            return {"trend": "insufficient", "description": "有效数据不足，无法分析趋势"}

        values = [ind.numeric_value for ind in sorted_indicators]
        n = len(values)
        
        x = np.arange(n)
        y = np.array(values)
        
        slope, intercept = np.polyfit(x, y, 1)
        
        if abs(slope) < 0.01:
            trend = "stable"
            description = "指标基本稳定"
        elif slope > 0:
            trend = "rising"
            description = "指标呈上升趋势"
        else:
            trend = "falling"
            description = "指标呈下降趋势"

        avg_value = np.mean(y)
        std_dev = np.std(y)
        min_value = np.min(y)
        max_value = np.max(y)

        latest_value = values[-1]
        previous_value = values[-2] if len(values) >= 2 else None
        change_percent = ((latest_value - previous_value) / previous_value * 100) if previous_value else None

        abnormal_count = sum(1 for ind in indicators if ind.is_abnormal)
        abnormal_rate = abnormal_count / len(indicators) * 100

        return {
            "trend": trend,
            "description": description,
            "slope": round(slope, 4),
            "intercept": round(intercept, 4),
            "average": round(avg_value, 2),
            "std_dev": round(std_dev, 2),
            "min": round(min_value, 2),
            "max": round(max_value, 2),
            "latest_value": round(latest_value, 2),
            "previous_value": round(previous_value, 2) if previous_value else None,
            "change_percent": round(change_percent, 2) if change_percent else None,
            "abnormal_count": abnormal_count,
            "abnormal_rate": round(abnormal_rate, 2),
            "data_points": len(sorted_indicators),
            "date_range": {
                "start": sorted_indicators[0].measure_date,
                "end": sorted_indicators[-1].measure_date
            }
        }

    @staticmethod
    def generate_health_report(member_id: int, 
                               indicators_by_category: Dict[str, List[HealthIndicator]]
                               ) -> Dict[str, Any]:
        report = {
            "summary": {},
            "categories": {},
            "warnings": [],
            "suggestions": []
        }

        total_indicators = 0
        abnormal_indicators = 0

        for category, indicators in indicators_by_category.items():
            category_analysis = TrendAnalysis.analyze_category(indicators)
            report["categories"][category] = category_analysis
            
            total_indicators += category_analysis["total_count"]
            abnormal_indicators += category_analysis["abnormal_count"]

            if category_analysis["has_warning"]:
                report["warnings"].extend(category_analysis["warnings"])

        health_score = TrendAnalysis.calculate_health_score(indicators_by_category)
        overall_status = TrendAnalysis.get_health_status(health_score)

        report["summary"] = {
            "total_indicators": total_indicators,
            "abnormal_indicators": abnormal_indicators,
            "normal_rate": round((total_indicators - abnormal_indicators) / total_indicators * 100, 1) if total_indicators > 0 else 0,
            "health_score": health_score,
            "overall_status": overall_status,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        report["suggestions"] = TrendAnalysis.generate_suggestions(report)

        return report

    @staticmethod
    def analyze_category(indicators: List[HealthIndicator]) -> Dict[str, Any]:
        if not indicators:
            return {
                "total_count": 0,
                "abnormal_count": 0,
                "has_warning": False,
                "warnings": [],
                "indicators": {}
            }

        total_count = len(indicators)
        abnormal_count = sum(1 for ind in indicators if ind.is_abnormal)
        has_warning = abnormal_count > 0
        warnings = []

        latest_by_indicator = {}
        for ind in indicators:
            key = ind.indicator_code
            if key not in latest_by_indicator or parse_date(ind.measure_date) > parse_date(latest_by_indicator[key].measure_date):
                latest_by_indicator[key] = ind

        indicator_details = {}
        for code, ind in latest_by_indicator.items():
            status, color = TrendAnalysis.get_indicator_status(ind)
            indicator_details[code] = {
                "name": ind.indicator_name,
                "value": ind.value,
                "unit": ind.unit,
                "reference_range": ind.reference_range,
                "status": status,
                "is_abnormal": ind.is_abnormal,
                "measure_date": ind.measure_date
            }

            if ind.is_abnormal:
                warnings.append({
                    "indicator": ind.indicator_name,
                    "value": ind.value,
                    "reference": ind.reference_range,
                    "status": status
                })

        return {
            "total_count": total_count,
            "abnormal_count": abnormal_count,
            "has_warning": has_warning,
            "warnings": warnings,
            "indicators": indicator_details
        }

    @staticmethod
    def get_indicator_status(indicator: HealthIndicator) -> Tuple[str, str]:
        if not indicator.is_abnormal:
            return "正常", "#4CAF50"

        val = indicator.numeric_value
        if val is None or not indicator.reference_range:
            return "异常", "#F44336"

        import re
        match = re.match(r"([\d.]+)\s*[-~至]\s*([\d.]+)", indicator.reference_range)
        if match:
            low = float(match.group(1))
            high = float(match.group(2))
            if val < low:
                return "偏低", "#2196F3"
            elif val > high:
                return "偏高", "#F44336"

        return "异常", "#F44336"

    @staticmethod
    def calculate_health_score(indicators_by_category: Dict[str, List[HealthIndicator]]) -> int:
        if not indicators_by_category:
            return 0

        total_score = 0
        total_weight = 0

        category_weights = {
            "blood_routine": 20,
            "blood_chemistry": 35,
            "urine_routine": 15,
            "vital_signs": 30,
        }

        for category, indicators in indicators_by_category.items():
            if not indicators:
                continue

            weight = category_weights.get(category, 10)

            latest_by_indicator = {}
            for ind in indicators:
                key = ind.indicator_code
                if key not in latest_by_indicator or parse_date(ind.measure_date) > parse_date(latest_by_indicator[key].measure_date):
                    latest_by_indicator[key] = ind

            category_score = 0
            count = 0
            for ind in latest_by_indicator.values():
                if ind.is_abnormal:
                    category_score += 50
                else:
                    category_score += 100
                count += 1

            if count > 0:
                avg_category_score = category_score / count
                total_score += avg_category_score * weight
                total_weight += weight

        return round(total_score / total_weight) if total_weight > 0 else 0

    @staticmethod
    def get_health_status(score: int) -> Tuple[str, str]:
        if score >= 90:
            return "优秀", "#4CAF50"
        elif score >= 75:
            return "良好", "#8BC34A"
        elif score >= 60:
            return "一般", "#FF9800"
        else:
            return "较差", "#F44336"

    @staticmethod
    def generate_suggestions(report: Dict[str, Any]) -> List[str]:
        suggestions = []
        warnings = report.get("warnings", [])

        if not warnings:
            suggestions.append("您的各项指标基本正常，请继续保持健康的生活方式！")
            suggestions.append("建议定期进行体检，持续关注健康状况。")
            return suggestions

        warning_indicators = [w["indicator"] for w in warnings]

        blood_pressure_indicators = ["收缩压", "舒张压", "血压"]
        if any(ind in warning_indicators for ind in blood_pressure_indicators):
            suggestions.append("血压异常，建议减少盐分摄入，保持规律作息，定期监测血压。")

        blood_sugar_indicators = ["空腹血糖", "血糖", "GLU"]
        if any(ind in warning_indicators for ind in blood_sugar_indicators):
            suggestions.append("血糖异常，建议控制碳水化合物摄入，适量运动，定期检测血糖。")

        lipid_indicators = ["总胆固醇", "甘油三酯", "低密度脂蛋白", "TC", "TG", "LDL"]
        if any(ind in warning_indicators for ind in lipid_indicators):
            suggestions.append("血脂异常，建议减少高脂肪食物摄入，增加有氧运动。")

        liver_indicators = ["谷丙转氨酶", "谷草转氨酶", "ALT", "AST"]
        if any(ind in warning_indicators for ind in liver_indicators):
            suggestions.append("肝功能指标异常，建议避免饮酒，保证充足睡眠，定期复查。")

        kidney_indicators = ["肌酐", "尿素氮", "尿酸", "CRE", "BUN", "UA"]
        if any(ind in warning_indicators for ind in kidney_indicators):
            suggestions.append("肾功能指标异常，建议适量饮水，避免高嘌呤食物，定期复查。")

        blood_routine_indicators = ["白细胞计数", "红细胞计数", "血红蛋白", "血小板计数", "WBC", "RBC", "HGB", "PLT"]
        if any(ind in warning_indicators for ind in blood_routine_indicators):
            suggestions.append("血常规指标异常，建议注意休息，均衡营养，必要时就医进一步检查。")

        suggestions.append("建议及时就医咨询，根据医生建议进行进一步检查和治疗。")
        suggestions.append("保持良好的生活习惯，合理饮食，适量运动，充足睡眠。")

        return suggestions

    @staticmethod
    def predict_next_value(indicators: List[HealthIndicator]) -> Optional[Dict[str, Any]]:
        if len(indicators) < 3:
            return None

        sorted_indicators = sorted(
            [ind for ind in indicators if ind.numeric_value is not None],
            key=lambda x: parse_date(x.measure_date) or datetime.min
        )

        if len(sorted_indicators) < 3:
            return None

        values = [ind.numeric_value for ind in sorted_indicators]
        n = len(values)
        x = np.arange(n)

        slope, intercept = np.polyfit(x, values, 1)

        next_x = n
        next_value = slope * next_x + intercept

        last_date = parse_date(sorted_indicators[-1].measure_date)
        prev_date = parse_date(sorted_indicators[-2].measure_date) if len(sorted_indicators) >= 2 else last_date

        if last_date and prev_date:
            interval = (last_date - prev_date).days
            next_date = last_date + np.timedelta64(interval, 'D')
            next_date_str = next_date.strftime("%Y-%m-%d")
        else:
            next_date_str = "预计下次检查日期"

        return {
            "predicted_value": round(next_value, 2),
            "predicted_date": next_date_str,
            "trend_slope": round(slope, 4),
            "confidence": min(0.9, 0.5 + n * 0.05)
        }
