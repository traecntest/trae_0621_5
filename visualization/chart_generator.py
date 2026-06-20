import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import io
from config import COLORS, FONT_FAMILY, MEDICAL_INDICATORS
from model.models import HealthIndicator
from utils.helpers import parse_date, format_date

try:
    rcParams["font.sans-serif"] = [FONT_FAMILY, "Microsoft YaHei", "SimHei", "Arial Unicode MS"]
    rcParams["axes.unicode_minus"] = False
except:
    pass

plt.style.use('seaborn-v0_8-whitegrid')


class ChartGenerator:
    @staticmethod
    def create_trend_chart(indicators: List[HealthIndicator], 
                           title: str = "", figsize: Tuple[int, int] = (10, 6)) -> Figure:
        fig, ax = plt.subplots(figsize=figsize)
        
        if not indicators:
            ax.text(0.5, 0.5, "暂无数据", ha="center", va="center", 
                    fontsize=14, color="#999999", transform=ax.transAxes)
            ax.set_title(title or "健康指标趋势图")
            return fig

        dates = []
        values = []
        abnormal_flags = []
        
        for ind in indicators:
            dt = parse_date(ind.measure_date)
            if dt and ind.numeric_value is not None:
                dates.append(dt)
                values.append(ind.numeric_value)
                abnormal_flags.append(ind.is_abnormal)

        if not dates:
            ax.text(0.5, 0.5, "数据格式错误", ha="center", va="center", 
                    fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        sorted_indices = np.argsort(dates)
        dates = [dates[i] for i in sorted_indices]
        values = [values[i] for i in sorted_indices]
        abnormal_flags = [abnormal_flags[i] for i in sorted_indices]

        ax.plot(dates, values, marker='o', linewidth=2, markersize=8,
                color=COLORS["primary"], label=indicators[0].indicator_name,
                markeredgecolor='white', markeredgewidth=2)

        for i, (date, value, is_abnormal) in enumerate(zip(dates, values, abnormal_flags)):
            if is_abnormal:
                ax.scatter([date], [value], color=COLORS["danger"], s=150, zorder=5,
                           edgecolors='white', linewidths=2, label="异常值" if i == 0 else "")

        ref_range = indicators[0].reference_range
        if ref_range:
            import re
            match = re.match(r"([\d.]+)\s*[-~至]\s*([\d.]+)", ref_range)
            if match:
                low = float(match.group(1))
                high = float(match.group(2))
                ax.axhline(y=low, color=COLORS["secondary"], linestyle='--', 
                          linewidth=1, alpha=0.7, label=f"参考下限: {low}")
                ax.axhline(y=high, color=COLORS["secondary"], linestyle='--', 
                          linewidth=1, alpha=0.7, label=f"参考上限: {high}")
                ax.fill_between(dates, low, high, color=COLORS["secondary"], alpha=0.1)

        ax.set_xlabel("检查日期", fontsize=12, fontweight='bold')
        ax.set_ylabel(f"{indicators[0].indicator_name} ({indicators[0].unit})", 
                     fontsize=12, fontweight='bold')
        ax.set_title(title or f"{indicators[0].indicator_name} 变化趋势", 
                    fontsize=14, fontweight='bold', pad=20)
        
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.legend(loc="best", fontsize=10)
        
        fig.autofmt_xdate()
        fig.tight_layout()
        
        return fig

    @staticmethod
    def create_category_comparison_chart(indicators_by_category: Dict[str, List[HealthIndicator]],
                                         title: str = "", 
                                         figsize: Tuple[int, int] = (12, 8)) -> Figure:
        fig, ax = plt.subplots(figsize=figsize)
        
        categories = list(indicators_by_category.keys())
        if not categories:
            ax.text(0.5, 0.5, "暂无数据", ha="center", va="center", 
                    fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        all_data = []
        category_labels = []
        colors_list = [COLORS["primary"], COLORS["secondary"], COLORS["accent"], 
                       COLORS["danger"], "#9C27B0", "#00BCD4"]

        for i, category in enumerate(categories):
            indicators = indicators_by_category[category]
            if indicators:
                latest_ind = indicators[-1]
                if latest_ind.numeric_value is not None:
                    all_data.append(latest_ind.numeric_value)
                    category_labels.append(latest_ind.indicator_name)

        if not all_data:
            ax.text(0.5, 0.5, "数据格式错误", ha="center", va="center", 
                    fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        x_pos = np.arange(len(category_labels))
        bars = ax.bar(x_pos, all_data, width=0.6, 
                      color=[colors_list[i % len(colors_list)] for i in range(len(category_labels))],
                      edgecolor='white', linewidth=2)

        for bar, value in zip(bars, all_data):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                   f"{value:.1f}", ha='center', va='bottom', fontsize=10, fontweight='bold')

        ax.set_xlabel("指标名称", fontsize=12, fontweight='bold')
        ax.set_ylabel("指标值", fontsize=12, fontweight='bold')
        ax.set_title(title or "最新体检指标对比", fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(category_labels, rotation=45, ha='right', fontsize=10)
        ax.grid(True, alpha=0.3, axis='y', linestyle='--')

        fig.tight_layout()
        return fig

    @staticmethod
    def create_radar_chart(indicators: List[HealthIndicator], 
                           title: str = "", figsize: Tuple[int, int] = (8, 8)) -> Figure:
        fig = plt.figure(figsize=figsize)
        ax = fig.add_subplot(111, projection='polar')

        if not indicators:
            ax.text(0.5, 0.5, "暂无数据", ha="center", va="center", 
                    fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        categories = []
        values = []
        reference_values = []

        for ind in indicators:
            if ind.numeric_value is not None and ind.reference_range:
                import re
                match = re.match(r"([\d.]+)\s*[-~至]\s*([\d.]+)", ind.reference_range)
                if match:
                    low = float(match.group(1))
                    high = float(match.group(2))
                    mid = (low + high) / 2
                    normalized = (ind.numeric_value - low) / (high - low) if high != low else 1.0
                    categories.append(ind.indicator_name)
                    values.append(min(max(normalized, 0), 2))
                    reference_values.append(1.0)

        if not categories:
            ax.text(0.5, 0.5, "可分析数据不足", ha="center", va="center", 
                    fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        N = len(categories)
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        angles += angles[:1]
        values += values[:1]
        reference_values += reference_values[:1]

        ax.plot(angles, values, 'o-', linewidth=2, color=COLORS["primary"], 
                label="实际值", markersize=8)
        ax.fill(angles, values, color=COLORS["primary"], alpha=0.25)

        ax.plot(angles, reference_values, '--', linewidth=2, color=COLORS["secondary"], 
                label="参考中值")

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=10, fontweight='bold')
        ax.set_ylim(0, 2)
        ax.set_yticks([0.5, 1.0, 1.5])
        ax.set_yticklabels(["偏低", "正常", "偏高"], fontsize=9)
        ax.set_title(title or "健康指标雷达图", fontsize=14, fontweight='bold', pad=20)
        ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=10)

        fig.tight_layout()
        return fig

    @staticmethod
    def create_bmi_chart(heights: List[float], weights: List[float], 
                         dates: List[str], title: str = "",
                         figsize: Tuple[int, int] = (10, 6)) -> Figure:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)

        if not heights or not weights or not dates:
            for ax in [ax1, ax2]:
                ax.text(0.5, 0.5, "暂无数据", ha="center", va="center", 
                        fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        parsed_dates = [parse_date(d) for d in dates if parse_date(d)]
        valid_indices = [i for i, d in enumerate(parsed_dates) if d is not None]
        
        if not valid_indices:
            for ax in [ax1, ax2]:
                ax.text(0.5, 0.5, "数据格式错误", ha="center", va="center", 
                        fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        sorted_indices = np.argsort([parsed_dates[i] for i in valid_indices])
        valid_indices = [valid_indices[i] for i in sorted_indices]

        h = [heights[i] for i in valid_indices]
        w = [weights[i] for i in valid_indices]
        d = [parsed_dates[i] for i in valid_indices]
        bmi = [round(w[i] / ((h[i]/100) ** 2), 1) for i in range(len(h))]

        ax1.plot(d, bmi, marker='o', linewidth=2, markersize=8,
                color=COLORS["accent"], markeredgecolor='white', markeredgewidth=2)
        ax1.axhline(y=18.5, color=COLORS["primary"], linestyle='--', linewidth=1, label="偏瘦")
        ax1.axhline(y=24, color=COLORS["secondary"], linestyle='--', linewidth=1, label="正常上限")
        ax1.axhline(y=28, color=COLORS["danger"], linestyle='--', linewidth=1, label="肥胖")
        
        ax1.fill_between(d, 18.5, 24, color=COLORS["secondary"], alpha=0.1)
        
        ax1.set_xlabel("日期", fontsize=11, fontweight='bold')
        ax1.set_ylabel("BMI指数", fontsize=11, fontweight='bold')
        ax1.set_title("BMI变化趋势", fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.legend(fontsize=8)
        fig.autofmt_xdate()

        bmi_categories = {"偏瘦": 0, "正常": 0, "偏胖": 0, "肥胖": 0}
        for b in bmi:
            if b < 18.5:
                bmi_categories["偏瘦"] += 1
            elif b < 24:
                bmi_categories["正常"] += 1
            elif b < 28:
                bmi_categories["偏胖"] += 1
            else:
                bmi_categories["肥胖"] += 1

        labels = list(bmi_categories.keys())
        sizes = list(bmi_categories.values())
        colors_pie = [COLORS["primary"], COLORS["secondary"], COLORS["accent"], COLORS["danger"]]
        
        wedges, texts, autotexts = ax2.pie(sizes, labels=labels, colors=colors_pie,
                                           autopct='%1.1f%%', startangle=90,
                                           textprops={'fontsize': 10})
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        ax2.set_title("BMI分布", fontsize=12, fontweight='bold')

        fig.suptitle(title or "体重指数分析", fontsize=14, fontweight='bold')
        fig.tight_layout()
        
        return fig

    @staticmethod
    def create_abnormal_statistics_chart(abnormal_counts: Dict[str, int],
                                         title: str = "", 
                                         figsize: Tuple[int, int] = (10, 6)) -> Figure:
        fig, ax = plt.subplots(figsize=figsize)

        if not abnormal_counts:
            ax.text(0.5, 0.5, "暂无异常数据", ha="center", va="center", 
                    fontsize=14, color="#999999", transform=ax.transAxes)
            return fig

        categories = list(abnormal_counts.keys())
        counts = list(abnormal_counts.values())

        sorted_indices = np.argsort(counts)[::-1]
        categories = [categories[i] for i in sorted_indices]
        counts = [counts[i] for i in sorted_indices]

        colors = [COLORS["danger"] if c > 3 else COLORS["accent"] for c in counts]

        y_pos = np.arange(len(categories))
        bars = ax.barh(y_pos, counts, color=colors, edgecolor='white', linewidth=2)

        for bar, count in zip(bars, counts):
            width = bar.get_width()
            ax.text(width + 0.1, bar.get_y() + bar.get_height()/2.,
                   str(count), ha='left', va='center', fontsize=11, fontweight='bold')

        ax.set_yticks(y_pos)
        ax.set_yticklabels(categories, fontsize=11, fontweight='bold')
        ax.set_xlabel("异常次数", fontsize=12, fontweight='bold')
        ax.set_title(title or "异常指标统计", fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='x', linestyle='--')
        ax.invert_yaxis()

        fig.tight_layout()
        return fig

    @staticmethod
    def figure_to_bytes(fig: Figure, format: str = 'png') -> bytes:
        buf = io.BytesIO()
        fig.savefig(buf, format=format, dpi=100, bbox_inches='tight')
        buf.seek(0)
        data = buf.getvalue()
        plt.close(fig)
        return data

    @staticmethod
    def create_canvas(fig: Figure) -> FigureCanvas:
        return FigureCanvas(fig)

    @staticmethod
    def create_toolbar(canvas: FigureCanvas, parent=None) -> NavigationToolbar:
        return NavigationToolbar(canvas, parent)
