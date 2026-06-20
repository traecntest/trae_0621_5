from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from PySide6.QtWidgets import QMessageBox, QFileDialog
from PySide6.QtGui import QPixmap
from view.analysis_page import AnalysisPage
from model.dao import FamilyMemberDAO, HealthIndicatorDAO
from model.models import HealthIndicator
from visualization.chart_generator import ChartGenerator
from visualization.trend_analysis import TrendAnalysis
from config import MEDICAL_INDICATORS
from utils.helpers import parse_date, format_date


class AnalysisController:
    def __init__(self, view: AnalysisPage):
        self.view = view
        self.member_dao = FamilyMemberDAO()
        self.indicator_dao = HealthIndicatorDAO()
        self.chart_generator = ChartGenerator()
        self.trend_analyzer = TrendAnalysis()
        self.current_member_id: Optional[int] = None
        self.current_category: str = "blood_routine"
        self.current_date_range: str = "3m"
        self.selected_indicators: List[Dict[str, Any]] = []
        self._connect_signals()

    def _connect_signals(self):
        self.view.member_changed.connect(self._on_member_changed)
        self.view.category_changed.connect(self._on_category_changed)
        self.view.indicators_selected.connect(self._on_indicators_selected)
        self.view.date_range_changed.connect(self._on_date_range_changed)
        self.view.export_clicked.connect(self._on_export_clicked)

    def set_current_member(self, member_id: int):
        self.current_member_id = member_id
        index = self.view.member_combo.findData(member_id)
        if index >= 0:
            self.view.member_combo.setCurrentIndex(index)
        self._update_chart()

    def load_all_data(self):
        members = self.member_dao.get_all()
        members_list = [{"id": m.id, "name": m.name} for m in members]
        self.view.set_members(members_list)
        if members:
            self.current_member_id = members[0].id
            self._update_indicator_list()

    def refresh(self):
        self.load_all_data()
        if self.current_member_id:
            self._update_chart()

    def _on_member_changed(self, member_id: int):
        self.current_member_id = member_id
        self._update_chart()

    def _on_category_changed(self, category: str):
        self.current_category = category
        self._update_indicator_list()

    def _on_indicators_selected(self, indicators: List[Dict[str, Any]]):
        self.selected_indicators = indicators
        self._update_chart()

    def _on_date_range_changed(self, date_range: str):
        self.current_date_range = date_range
        self._update_chart()

    def _on_export_clicked(self):
        pass

    def _update_indicator_list(self):
        from config import MEDICAL_INDICATORS
        indicators = MEDICAL_INDICATORS.get(self.current_category, [])
        self.view.set_indicators(indicators)
        if indicators:
            self.selected_indicators = [indicators[0]]

    def _get_date_range_start(self) -> Optional[str]:
        now = datetime.now()
        if self.current_date_range == "1m":
            start = now - timedelta(days=30)
        elif self.current_date_range == "3m":
            start = now - timedelta(days=90)
        elif self.current_date_range == "6m":
            start = now - timedelta(days=180)
        elif self.current_date_range == "1y":
            start = now - timedelta(days=365)
        else:
            return None
        return start.strftime("%Y-%m-%d")

    def _update_chart(self):
        if not self.current_member_id or not self.selected_indicators:
            self.view._init_empty_chart()
            self.view._show_empty_analysis()
            return

        chart_data = {
            "dates": [],
            "indicators": {}
        }
        analysis_results = []

        start_date = self._get_date_range_start()

        all_dates = set()
        indicator_values = {}

        for indicator in self.selected_indicators:
            indicator_code = indicator.get("code", "")
            indicator_name = indicator.get("name", "")
            category = indicator.get("category", self.current_category)

            indicators_data = self.indicator_dao.get_by_member_and_indicator(
                self.current_member_id, indicator_code, category
            )

            if start_date:
                indicators_data = [
                    ind for ind in indicators_data
                    if ind.measure_date >= start_date
                ]

            values = []
            for ind in indicators_data:
                date_str = ind.measure_date
                all_dates.add(date_str)

                if indicator_code not in indicator_values:
                    indicator_values[indicator_code] = {}
                indicator_values[indicator_code][date_str] = ind.numeric_value

            if indicators_data:
                chart_data["indicators"][indicator_name] = []
                analysis_results.append(self._analyze_trend(indicators_data, indicator))

        sorted_dates = sorted(all_dates)
        chart_data["dates"] = sorted_dates

        for indicator in self.selected_indicators:
            indicator_name = indicator.get("name", "")
            indicator_code = indicator.get("code", "")
            if indicator_name in chart_data["indicators"]:
                for date_str in sorted_dates:
                    val = indicator_values.get(indicator_code, {}).get(date_str)
                    chart_data["indicators"][indicator_name].append(val)

        if chart_data["dates"] and chart_data["indicators"]:
            self.view.update_chart(chart_data)
            self.view.set_trend_analysis(analysis_results)
        else:
            self.view._init_empty_chart()
            self.view._show_empty_analysis()

    def _analyze_trend(self, indicators: List[HealthIndicator], indicator_info: Dict[str, Any]) -> Dict[str, Any]:
        if not indicators:
            return {}

        latest = indicators[-1]
        values = [ind.numeric_value for ind in indicators if ind.numeric_value is not None]

        if len(values) >= 2:
            first_half = values[:len(values)//2]
            second_half = values[len(values)//2:]
            avg_first = sum(first_half) / len(first_half) if first_half else 0
            avg_second = sum(second_half) / len(second_half) if second_half else 0

            if avg_second > avg_first * 1.05:
                trend = "up"
            elif avg_second < avg_first * 0.95:
                trend = "down"
            else:
                trend = "stable"
        else:
            trend = "stable"

        is_abnormal = latest.is_abnormal == 1
        ref_range = indicator_info.get("range", latest.reference_range)

        if is_abnormal:
            health_score = 50
        elif trend == "stable":
            health_score = 90
        else:
            health_score = 75

        return {
            "name": indicator_info.get("name", latest.indicator_name),
            "current_value": latest.value,
            "unit": indicator_info.get("unit", latest.unit),
            "ref_range": ref_range,
            "trend": trend,
            "is_abnormal": is_abnormal,
            "health_score": health_score
        }
