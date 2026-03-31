"""P&L分析器 - 量价分离损益分析"""

import base64
from io import BytesIO
from typing import Dict, List, Tuple, Optional
import pandas as pd
import matplotlib.pyplot as plt

from .data_loader import DRGGroup, PnLResult


def decompose_pnl(baseline: Dict[int, List[DRGGroup]], current: Dict[int, List[DRGGroup]]) -> PnLResult:
    """
    量价分离分解：将两年间收入变化分解为量贡献和价贡献

    基于 Hilo 分解法:
    - 量贡献：假设分值变化但汇率不变
    - 价贡献：假设汇率变化但分值不变
    - 交互效应：归入价贡献

    Args:
        baseline: 基准年数据 {年份: [DRGGroup]}
        current: 当前年数据 {年份: [DRGGroup]}

    Returns:
        PnLResult - 分解结果
    """
    # 获取基准年和当前年的平均汇率
    base_year = list(baseline.keys())[0]
    curr_year = list(current.keys())[0]

    base_groups = baseline[base_year]
    curr_groups = current[curr_year]

    # 构建病组索引
    base_dict = {g.code: g for g in base_groups}
    curr_dict = {g.code: g for g in curr_groups}

    # 计算汇率（加权平均单价）
    base_rate = _weighted_avg_rate(base_groups)
    curr_rate = _weighted_avg_rate(curr_groups)

    total_change = 0.0
    volume_contribution = 0.0
    price_contribution = 0.0
    details = []

    # 遍历所有病组
    all_codes = set(base_dict.keys()) | set(curr_dict.keys())

    for code in all_codes:
        base_g = base_dict.get(code)
        curr_g = curr_dict.get(code)

        if base_g is None:
            # 新增病组
            base_income = 0
            curr_income = curr_g.hospital_revenue
            vol_contrib = curr_g.score * base_rate - base_income if base_rate > 0 else 0
            price_contrib = 0
        elif curr_g is None:
            # 消失病组
            base_income = base_g.hospital_revenue
            curr_income = 0
            vol_contrib = 0 - base_income
            price_contrib = 0
        else:
            base_income = base_g.hospital_revenue
            curr_income = curr_g.hospital_revenue

            # 假设分值变化但汇率不变：新收入 = 新分值 × 基准汇率
            income_if_score_changes = curr_g.score * base_rate
            vol_contrib = income_if_score_changes - base_income

            # 假设汇率变化但分值不变：新收入 = 基准分值 × 新汇率
            income_if_rate_changes = base_g.score * curr_rate
            price_contrib = income_if_rate_changes - base_income

        change = curr_income - base_income
        total_change += change
        volume_contribution += vol_contrib
        price_contribution += price_contrib

        details.append({
            'DRG编码': code,
            'DRG名称': (curr_g or base_g).name,
            '基准收入(万)': round(base_income, 2),
            '当前收入(万)': round(curr_income, 2),
            '收入变化(万)': round(change, 2),
            '量贡献(万)': round(vol_contrib, 2),
            '价贡献(万)': round(price_contrib, 2),
        })

    # 交互效应 = 总变化 - 量贡献 - 价贡献
    interaction = total_change - volume_contribution - price_contribution
    # 将交互效应归入价贡献
    price_contribution += interaction

    return PnLResult(
        total_change=round(total_change, 2),
        volume_contribution=round(volume_contribution, 2),
        price_contribution=round(price_contribution, 2),
        interaction_effect=round(interaction, 2),
        details=details
    )


def _weighted_avg_rate(groups: List[DRGGroup]) -> float:
    """计算加权平均汇率"""
    total_revenue = sum(g.hospital_revenue for g in groups)
    if total_revenue == 0:
        return 0.0
    return sum(g.unit_price * g.hospital_revenue for g in groups) / total_revenue


def get_drg_pnl_details(baseline: Dict[int, List[DRGGroup]],
                        current: Dict[int, List[DRGGroup]]) -> pd.DataFrame:
    """
    获取分病组的量价贡献明细

    Returns:
        DataFrame - 包含每个病组的详细信息
    """
    result = decompose_pnl(baseline, current)
    df = pd.DataFrame(result.details)

    if len(df) > 0:
        # 计算变化率
        df['变化率(%)'] = ((df['当前收入(万)'] - df['基准收入(万)']) / df['基准收入(万)'] * 100).round(2)
        df['变化率(%)'] = df['变化率(%)'].replace([float('inf'), float('-inf')], 0).fillna(0)

        # 按收入变化降序排列
        df = df.sort_values('收入变化(万)', ascending=False)

        # 添加分类标签
        df['类型'] = df.apply(lambda x: '量价双升' if x['量贡献(万)'] > 0 and x['价贡献(万)'] > 0
                              else ('量价双杀' if x['量贡献(万)'] < 0 and x['价贡献(万)'] < 0
                                   else ('升值受益' if x['价贡献(万)'] > 0
                                        else ('贬值受损' if x['价贡献(万)'] < 0 else '中性'))), axis=1)

    return df


def get_top_contributors(details: pd.DataFrame, n: int = 10) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    获取TOP-N贡献排行

    Returns:
        (top_gainers, top_losers) - 正贡献和负贡献最大的病组
    """
    if len(details) == 0:
        return pd.DataFrame(), pd.DataFrame()

    top_gainers = details.nlargest(n, '收入变化(万)')
    top_losers = details.nsmallest(n, '收入变化(万)')

    return top_gainers, top_losers


def summarize_by_category(details: pd.DataFrame) -> dict:
    """
    按汇率损益分类汇总

    Returns:
        dict - 分类统计
    """
    if len(details) == 0:
        return {}

    categories = {
        '量价双升': {'count': 0, 'total_change': 0},
        '量价双杀': {'count': 0, 'total_change': 0},
        '汇率升值受益': {'count': 0, 'total_change': 0},
        '汇率贬值受损': {'count': 0, 'total_change': 0},
        '中性': {'count': 0, 'total_change': 0},
    }

    for _, row in details.iterrows():
        cat = row.get('类型', '中性')
        if cat in categories:
            categories[cat]['count'] += 1
            categories[cat]['total_change'] += row['收入变化(万)']

    return categories


def plot_pnl_breakdown(pnl_by_year: Dict[int, Tuple[float, float]], output_path: str = None) -> Optional[str]:
    """
    绘制堆叠柱状图展示量价贡献

    Args:
        pnl_by_year: {年份: (量贡献, 价贡献)}
        output_path: 输出路径（可选，如果为None则返回base64）

    Returns:
        如果output_path为None，返回base64编码的PNG字符串；否则返回None
    """
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    years = sorted(pnl_by_year.keys())
    volumes = [pnl_by_year[y][0] for y in years]
    prices = [pnl_by_year[y][1] for y in years]

    fig, ax = plt.subplots(figsize=(12, 6))

    x = range(len(years))
    bar_width = 0.6

    # 堆叠柱状图
    bars1 = ax.bar(x, volumes, bar_width, label='量贡献', color='#1890ff')
    bars2 = ax.bar(x, prices, bar_width, bottom=volumes, label='价贡献', color='#fa8c16')

    # 零线
    ax.axhline(y=0, color='gray', linestyle='--', linewidth=1)

    # 设置坐标轴
    ax.set_xticks(x)
    ax.set_xticklabels(years)
    ax.set_xlabel('年份', fontsize=12)
    ax.set_ylabel('收益变化（万元）', fontsize=12)
    ax.set_title('年度收益变化量价分解', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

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


def plot_drg_heatmap(drg_changes: pd.DataFrame, output_path: str) -> None:
    """
    绘制病组收益变化热力图（带聚类排序）

    Args:
        drg_changes: DataFrame - 包含 DRG编码、DRG名称、各年份变化
        output_path: 输出路径
    """
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    if len(drg_changes) == 0:
        return

    # 选择关键列
    cols = [c for c in drg_changes.columns if '变化' in c and '万' in c]
    if not cols:
        return

    data_matrix = drg_changes[cols].values.astype(float)
    drg_codes = drg_changes['DRG编码'].values

    # 使用层次聚类对病组进行排序，使相似变化模式的病组靠近
    try:
        from scipy.cluster.hierarchy import linkage, dendrogram, leaves_list
        from scipy.spatial.distance import pdist

        # 计算层次聚类
        # 使用欧氏距离和Ward方法
        if len(data_matrix) > 1:
            # 计算两两之间的距离
            distances = pdist(data_matrix, metric='euclidean')
            # 进行层次聚类
            linkage_matrix = linkage(distances, method='ward')
            # 获取聚类后的排序索引
            sorted_idx = leaves_list(linkage_matrix)
        else:
            sorted_idx = range(len(data_matrix))

        # 根据聚类排序重排数据和标签
        data_matrix = data_matrix[sorted_idx]
        drg_codes = drg_codes[sorted_idx]

    except ImportError:
        # 如果scipy不可用，跳过聚类
        pass

    fig, ax = plt.subplots(figsize=(12, max(8, len(drg_changes) * 0.3)))

    # 设置颜色范围
    vmax = abs(data_matrix).max()
    vmin = -vmax

    im = ax.imshow(data_matrix, cmap='RdYlGn', aspect='auto', vmin=vmin, vmax=vmax)

    # 设置坐标轴
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([c.replace('变化(万)', '') for c in cols], rotation=45, ha='right')
    ax.set_yticks(range(len(drg_codes)))
    ax.set_yticklabels(drg_codes, fontsize=8)

    # 添加数值标签
    for i in range(len(data_matrix)):
        for j in range(len(cols)):
            val = data_matrix[i, j]
            color = 'white' if abs(val) > vmax * 0.5 else 'black'
            ax.text(j, i, f'{val:.1f}', ha='center', va='center', color=color, fontsize=7)

    # 颜色条
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('收益变化（万元）', fontsize=10)

    ax.set_title('DRG病组收益变化热力图（聚类排序）', fontsize=14, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def calculate_multi_year_pnl(data: Dict[int, List[DRGGroup]], base_year: int) -> Dict[int, Dict[str, float]]:
    """
    计算多年份对比分析

    Returns:
        {年份: {总变化, 量贡献, 价贡献, 累计变化}}
    """
    result = {}
    cumulative = 0.0

    years = sorted(data.keys())

    for year in years:
        if year == base_year:
            result[year] = {
                '总变化': 0.0,
                '量贡献': 0.0,
                '价贡献': 0.0,
                '累计变化': 0.0
            }
            cumulative = 0.0
            continue

        baseline_data = {base_year: data[base_year]}
        current_data = {year: data[year]}

        pnl = decompose_pnl(baseline_data, current_data)
        cumulative += pnl.total_change

        result[year] = {
            '总变化': pnl.total_change,
            '量贡献': pnl.volume_contribution,
            '价贡献': pnl.price_contribution,
            '累计变化': round(cumulative, 2)
        }

    return result


def sensitivity_analysis(data: Dict[int, List[DRGGroup]], target_year: int,
                        scenarios: List[float] = None) -> pd.DataFrame:
    """
    汇率敏感性分析

    Args:
        data: 数据
        target_year: 目标年份
        scenarios: 汇率变化比例列表 [0.95, 0.90, 1.05, 1.10]

    Returns:
        DataFrame - 敏感性分析结果
    """
    if scenarios is None:
        scenarios = [0.90, 0.95, 1.05, 1.10]

    if target_year not in data:
        raise ValueError(f"目标年份 {target_year} 不在数据中")

    base_groups = data[target_year]
    base_revenue = sum(g.hospital_revenue for g in base_groups)
    base_rate = _weighted_avg_rate(base_groups)

    rows = []
    for scenario in scenarios:
        new_rate = base_rate * scenario
        # 计算假设新汇率下的收入变化
        new_revenue = sum(g.score * new_rate for g in base_groups)
        change = new_revenue - base_revenue
        change_pct = (change / base_revenue * 100) if base_revenue > 0 else 0

        rows.append({
            '情景': f'汇率×{scenario:.0%}',
            '假设汇率(元)': round(new_rate, 2),
            '总收入变化(万)': round(change, 2),
            '变化率(%)': round(change_pct, 2)
        })

    return pd.DataFrame(rows)
