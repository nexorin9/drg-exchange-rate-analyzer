"""HTML报告生成器 - 生成完整的分析报告"""

from typing import Dict, List, Tuple, Optional
import pandas as pd
from pathlib import Path

from .data_loader import DRGGroup, PnLResult


# 默认模板路径
DEFAULT_TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "report_template.html"


def _load_template(template_path: Path = None) -> str:
    """
    从文件加载HTML模板

    Args:
        template_path: 模板文件路径，默认为 templates/report_template.html

    Returns:
        HTML模板字符串
    """
    if template_path is None:
        template_path = DEFAULT_TEMPLATE_PATH

    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()


def render_year_cards(exchange_rates: Dict[int, float], base_year: int) -> str:
    """
    生成年度汇率卡片HTML

    Args:
        exchange_rates: {年份: 汇率指数}
        base_year: 基准年份

    Returns:
        HTML字符串
    """
    cards = []
    prev_rate = None

    for year in sorted(exchange_rates.keys()):
        rate = exchange_rates[year]

        if year == base_year:
            card_class = 'neutral'
            arrow = ''
            change = '基准年'
        elif rate > 100:
            card_class = 'up'
            arrow = '↑'
            change = f'+{rate - 100:.1f}'
        else:
            card_class = 'down'
            arrow = '↓'
            change = f'{rate - 100:.1f}'

        cards.append(f'''
        <div class="rate-card {card_class}">
            <div class="year">{year}年</div>
            <div class="rate">{rate:.1f}<span class="arrow">{arrow}</span></div>
            <div class="change">{change}</div>
        </div>
        ''')

        prev_rate = rate

    return '\n'.join(cards)


def render_sensitivity_table(sensitivity_df: pd.DataFrame) -> str:
    """
    生成汇率敏感性分析表格HTML

    Args:
        sensitivity_df: 敏感性分析结果DataFrame

    Returns:
        HTML字符串
    """
    if sensitivity_df is None or len(sensitivity_df) == 0:
        return '<p>无敏感性分析数据</p>'

    headers = ''.join(
        f'<th>{col}</th>'
        for col in sensitivity_df.columns
    )

    rows = []
    for _, row in sensitivity_df.iterrows():
        cells = []
        for col in sensitivity_df.columns:
            val = row[col]
            if isinstance(val, float):
                if '变化' in col or '率' in col:
                    val_str = f'{val:.2f}'
                    if val > 0:
                        cells.append(f'<td style="color:#ff4d4f">{val_str}</td>')
                    elif val < 0:
                        cells.append(f'<td style="color:#52c41a">{val_str}</td>')
                    else:
                        cells.append(f'<td>{val_str}</td>')
                else:
                    cells.append(f'<td>{val_str}</td>')
            else:
                cells.append(f'<td>{val}</td>')
        rows.append(f'<tr>{"".join(cells)}</tr>')

    return f'''
    <table>
        <thead><tr>{headers}</tr></thead>
        <tbody>{"".join(rows)}</tbody>
    </table>
    '''


def render_pnl_table(drg_details: pd.DataFrame, table_id: str = 'pnl-table',
                      filter_input_id: str = 'pnl-filter-input',
                      filter_info_id: str = 'pnl-filter-info') -> str:
    """
    生成可交互的P&L明细表格HTML（支持排序和筛选）

    Args:
        drg_details: 病组明细DataFrame
        table_id: 表格ID，用于JavaScript交互
        filter_input_id: 筛选输入框ID
        filter_info_id: 筛选结果信息ID

    Returns:
        HTML字符串
    """
    if len(drg_details) == 0:
        return '<p>无明细数据</p>'

    # 选择显示列
    display_cols = ['DRG编码', 'DRG名称', '基准收入(万)', '当前收入(万)',
                    '收入变化(万)', '量贡献(万)', '价贡献(万)', '变化率(%)', '类型']

    available_cols = [c for c in display_cols if c in drg_details.columns]
    df = drg_details[available_cols].head(50)

    # 带排序图标的表头
    headers = ''.join(
        f'<th data-col="{idx}">{col}<span class="sort-icon">▲</span></th>'
        for idx, col in enumerate(available_cols)
    )

    rows = []
    for _, row in df.iterrows():
        cells = []
        for col in available_cols:
            val = row[col]
            if isinstance(val, float):
                val_str = f'{val:.2f}'
                if '变化' in col and val > 0:
                    cells.append(f'<td style="color:#52c41a">{val_str}</td>')
                elif '变化' in col and val < 0:
                    cells.append(f'<td style="color:#ff4d4f">{val_str}</td>')
                else:
                    cells.append(f'<td>{val_str}</td>')
            else:
                cells.append(f'<td>{val}</td>')
        rows.append(f'<tr>{"".join(cells)}</tr>')

    filter_input_id_escaped = filter_input_id.replace('"', '&quot;')
    filter_info_id_escaped = filter_info_id.replace('"', '&quot;')

    return f'''
    <div class="table-filter">
        <input type="text" id="{filter_input_id}" placeholder="输入关键词筛选病组...">
        <div class="filter-info" id="{filter_info_id}">显示 {len(rows)} 条</div>
    </div>
    <table id="{table_id}">
        <thead><tr>{headers}</tr></thead>
        <tbody>{"".join(rows)}</tbody>
    </table>
    '''


def generate_html_report(exchange_rates: Dict[int, float],
                        pnl_result: PnLResult,
                        drg_details: pd.DataFrame,
                        top_gainers: pd.DataFrame,
                        top_losers: pd.DataFrame,
                        base_year: int,
                        output_path: str,
                        exchange_rate_chart_path: str = None,
                        pnl_chart_path: str = None,
                        sensitivity_df: pd.DataFrame = None,
                        template_path: Path = None,
                        single_file: bool = False,
                        exchange_rate_chart_base64: str = None,
                        pnl_chart_base64: str = None) -> None:
    """
    生成完整HTML报告

    Args:
        exchange_rates: 汇率数据
        pnl_result: P&L结果
        drg_details: 病组明细
        top_gainers: 正贡献病组
        top_losers: 负贡献病组
        base_year: 基准年份
        output_path: 输出路径
        exchange_rate_chart_path: 汇率图表路径（当single_file=False时使用）
        pnl_chart_path: P&L图表路径（当single_file=False时使用）
        sensitivity_df: 敏感性分析结果DataFrame
        template_path: 模板文件路径，默认为 templates/report_template.html
        single_file: 是否生成单文件HTML（图片嵌入base64）
        exchange_rate_chart_base64: 汇率图表base64字符串（当single_file=True时使用）
        pnl_chart_base64: P&L图表base64字符串（当single_file=True时使用）
    """
    from datetime import datetime

    # 从文件加载模板
    template = _load_template(template_path)

    # 年份卡片
    year_cards = render_year_cards(exchange_rates, base_year)

    # 图表 - 根据single_file模式选择不同的嵌入方式
    if single_file:
        exchange_rate_img = f'<img src="data:image/png;base64,{exchange_rate_chart_base64}" alt="汇率趋势" />' if exchange_rate_chart_base64 else ''
        pnl_img = f'<img src="data:image/png;base64,{pnl_chart_base64}" alt="P&L分解" />' if pnl_chart_base64 else ''
    else:
        exchange_rate_img = f'<img src="file:{exchange_rate_chart_path}" alt="汇率趋势" />' if exchange_rate_chart_path else ''
        pnl_img = f'<img src="file:{pnl_chart_path}" alt="P&L分解" />' if pnl_chart_path else ''

    # 汇总指标样式
    total_change = pnl_result.total_change
    total_change_class = 'positive' if total_change >= 0 else 'negative'
    volume_class = 'positive' if pnl_result.volume_contribution >= 0 else 'negative'
    price_class = 'positive' if pnl_result.price_contribution >= 0 else 'negative'

    # 年份范围
    years = sorted(exchange_rates.keys())
    year_range = f"{min(years)}-{max(years)}"

    # P&L表格（可交互）
    pnl_table = render_pnl_table(drg_details, 'pnl-table', 'pnl-filter-input', 'pnl-filter-info')
    top_gainers_table = render_pnl_table(top_gainers, 'top-gainers-table', 'gainers-filter-input', 'gainers-filter-info')
    top_losers_table = render_pnl_table(top_losers, 'top-losers-table', 'losers-filter-input', 'losers-filter-info')

    # 敏感性分析表格
    sensitivity_table = render_sensitivity_table(sensitivity_df) if sensitivity_df is not None else '<p>无敏感性分析数据</p>'

    # 替换模板
    html = template.format(
        generated_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        year_cards=year_cards,
        total_change=total_change,
        total_change_class=total_change_class,
        volume_contribution=pnl_result.volume_contribution,
        volume_class=volume_class,
        price_contribution=pnl_result.price_contribution,
        price_class=price_class,
        year_range=year_range,
        exchange_rate_chart=exchange_rate_img,
        pnl_chart=pnl_img,
        pnl_table=pnl_table,
        top_gainers_table=top_gainers_table,
        top_losers_table=top_losers_table,
        sensitivity_table=sensitivity_table
    )

    # 写入文件
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
