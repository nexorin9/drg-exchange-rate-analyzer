"""分值汇率计算引擎 - 基于基准年份计算各年汇率指数"""

import base64
from io import BytesIO
from typing import Dict, List, Optional
import pandas as pd
import matplotlib.pyplot as plt

from .data_loader import DRGGroup


def calculate_exchange_rates(data: Dict[int, List[DRGGroup]], base_year: int) -> Dict[int, float]:
    """
    计算各年汇率指数（基准年份=100）

    Args:
        data: {年份: 病组列表}
        base_year: 基准年份

    Returns:
        Dict[int, float] - {年份: 汇率指数}
    """
    if base_year not in data:
        raise ValueError(f"基准年份 {base_year} 不在数据中")

    # 计算基准年份的加权平均汇率
    base_groups = data[base_year]
    base_rate = _calculate_weighted_avg_rate(base_groups)

    if base_rate == 0:
        raise ValueError(f"基准年份 {base_year} 的平均汇率为0，无法计算")

    # 计算各年汇率指数
    rates = {}
    for year, groups in sorted(data.items()):
        year_rate = _calculate_weighted_avg_rate(groups)
        rates[year] = (year_rate / base_rate) * 100

    return rates


def _calculate_weighted_avg_rate(groups: List[DRGGroup]) -> float:
    """
    计算加权平均汇率 = Σ(单价×收入) / Σ收入
    """
    total_revenue = sum(g.hospital_revenue for g in groups)
    if total_revenue == 0:
        return 0.0

    weighted_sum = sum(g.unit_price * g.hospital_revenue for g in groups)
    return weighted_sum / total_revenue


def get_exchange_rate_summary(rates: Dict[int, float], base_year: int) -> pd.DataFrame:
    """
    获取汇率汇总表

    Args:
        rates: {年份: 汇率指数}
        base_year: 基准年份

    Returns:
        DataFrame - 包含年份、汇率指数、环比变化
    """
    rows = []
    prev_rate = None

    for year in sorted(rates.keys()):
        rate = rates[year]
        yoy_change = None
        if prev_rate is not None and prev_rate != 0:
            yoy_change = (rate - prev_rate) / prev_rate * 100

        rows.append({
            '年份': year,
            '汇率指数': round(rate, 2),
            '环比变化(%)': round(yoy_change, 2) if yoy_change is not None else None,
            '基准偏离(%)': round(rate - 100, 2)
        })
        prev_rate = rate

    return pd.DataFrame(rows)


def plot_exchange_rate_trend(rates: Dict[int, float], output_path: str = None) -> Optional[str]:
    """
    绘制汇率趋势折线图

    Args:
        rates: {年份: 汇率指数}
        output_path: 输出文件路径（可选，如果为None则返回base64）

    Returns:
        如果output_path为None，返回base64编码的PNG字符串；否则返回None
    """
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    years = sorted(rates.keys())
    values = [rates[y] for y in years]

    fig, ax = plt.subplots(figsize=(10, 6))

    # 绘制折线
    ax.plot(years, values, marker='o', linewidth=2, markersize=8, color='#1890ff')

    # 基准线
    ax.axhline(y=100, color='gray', linestyle='--', linewidth=1, label='基准(100)')

    # 标注数据点
    for x, y in zip(years, values):
        ax.annotate(f'{y:.1f}', (x, y), textcoords="offset points",
                   xytext=(0, 10), ha='center', fontsize=9)

    # 设置标题和标签
    ax.set_title('DRG分值汇率指数趋势', fontsize=14, fontweight='bold')
    ax.set_xlabel('年份', fontsize=12)
    ax.set_ylabel('汇率指数', fontsize=12)
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        return None
    else:
        # 返回base64编码
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        plt.close()
        buffer.seek(0)
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
