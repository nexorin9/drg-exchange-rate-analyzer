"""命令行入口"""

import argparse
import sys
from pathlib import Path
from typing import Dict, List

from .data_loader import DRGGroup, load_csv, load_excel
from .exchange_rate import calculate_exchange_rates, get_exchange_rate_summary, plot_exchange_rate_trend
from .pnl_analyzer import (decompose_pnl, get_drg_pnl_details, get_top_contributors,
                           plot_pnl_breakdown, calculate_multi_year_pnl, sensitivity_analysis)
from .report_generator import generate_html_report


# 内置示例数据（2022-2025年）
DEMO_DATA: Dict[int, List[DRGGroup]] = {
    2022: [
        DRGGroup('A01', '急性阑尾炎', 28.5, 85.0, 242.25),
        DRGGroup('A02', '胆囊炎', 35.2, 92.0, 323.84),
        DRGGroup('A03', '肺炎', 42.8, 78.5, 335.98),
        DRGGroup('A04', '心力衰竭', 55.3, 105.0, 580.65),
        DRGGroup('A05', '脑梗死', 48.6, 98.0, 476.28),
        DRGGroup('B01', '冠心病', 52.1, 95.0, 494.95),
        DRGGroup('B02', '心律失常', 38.7, 88.0, 340.56),
        DRGGroup('B03', '高血压', 25.4, 72.0, 182.88),
        DRGGroup('C01', '糖尿病', 30.2, 68.0, 205.36),
        DRGGroup('C02', '甲状腺疾病', 22.8, 75.0, 171.00),
        DRGGroup('D01', '胃癌根治术', 68.5, 120.0, 822.00),
        DRGGroup('D02', '结肠癌手术', 72.3, 115.0, 831.45),
        DRGGroup('D03', '乳腺癌手术', 65.8, 118.0, 776.44),
        DRGGroup('E01', '髋关节置换', 78.2, 135.0, 1055.70),
        DRGGroup('E02', '膝关节置换', 82.5, 132.0, 1089.00),
        DRGGroup('E03', '骨折复位', 38.4, 88.0, 337.92),
        DRGGroup('F01', '剖宫产', 45.6, 95.0, 433.20),
        DRGGroup('F02', '自然分娩', 28.3, 82.0, 232.06),
        DRGGroup('G01', '肾功能不全', 50.8, 98.0, 497.84),
        DRGGroup('G02', '尿路感染', 32.5, 75.0, 243.75),
    ],
    2023: [
        DRGGroup('A01', '急性阑尾炎', 28.5, 82.0, 233.70),
        DRGGroup('A02', '胆囊炎', 36.0, 88.0, 316.80),
        DRGGroup('A03', '肺炎', 43.5, 75.0, 326.25),
        DRGGroup('A04', '心力衰竭', 56.0, 100.0, 560.00),
        DRGGroup('A05', '脑梗死', 49.2, 94.0, 462.48),
        DRGGroup('B01', '冠心病', 53.0, 91.0, 482.30),
        DRGGroup('B02', '心律失常', 39.5, 85.0, 335.75),
        DRGGroup('B03', '高血压', 26.0, 70.0, 182.00),
        DRGGroup('C01', '糖尿病', 30.8, 66.0, 203.28),
        DRGGroup('C02', '甲状腺疾病', 23.2, 73.0, 169.36),
        DRGGroup('D01', '胃癌根治术', 70.0, 115.0, 805.00),
        DRGGroup('D02', '结肠癌手术', 73.8, 110.0, 811.80),
        DRGGroup('D03', '乳腺癌手术', 67.2, 113.0, 759.36),
        DRGGroup('E01', '髋关节置换', 80.0, 128.0, 1024.00),
        DRGGroup('E02', '膝关节置换', 84.0, 125.0, 1050.00),
        DRGGroup('E03', '骨折复位', 39.2, 85.0, 333.20),
        DRGGroup('F01', '剖宫产', 46.5, 92.0, 427.80),
        DRGGroup('F02', '自然分娩', 28.8, 80.0, 230.40),
        DRGGroup('G01', '肾功能不全', 51.5, 95.0, 489.25),
        DRGGroup('G02', '尿路感染', 33.0, 73.0, 240.90),
    ],
    2024: [
        DRGGroup('A01', '急性阑尾炎', 29.0, 78.0, 226.20),
        DRGGroup('A02', '胆囊炎', 36.5, 85.0, 310.25),
        DRGGroup('A03', '肺炎', 44.2, 72.0, 318.24),
        DRGGroup('A04', '心力衰竭', 57.0, 96.0, 547.20),
        DRGGroup('A05', '脑梗死', 50.0, 90.0, 450.00),
        DRGGroup('B01', '冠心病', 54.0, 88.0, 475.20),
        DRGGroup('B02', '心律失常', 40.2, 82.0, 329.64),
        DRGGroup('B03', '高血压', 26.5, 68.0, 180.20),
        DRGGroup('C01', '糖尿病', 31.5, 64.0, 201.60),
        DRGGroup('C02', '甲状腺疾病', 23.8, 71.0, 168.98),
        DRGGroup('D01', '胃癌根治术', 71.5, 110.0, 786.50),
        DRGGroup('D02', '结肠癌手术', 75.0, 105.0, 787.50),
        DRGGroup('D03', '乳腺癌手术', 68.5, 108.0, 739.80),
        DRGGroup('E01', '髋关节置换', 82.0, 122.0, 1000.40),
        DRGGroup('E02', '膝关节置换', 86.0, 120.0, 1032.00),
        DRGGroup('E03', '骨折复位', 40.0, 82.0, 328.00),
        DRGGroup('F01', '剖宫产', 47.2, 88.0, 415.36),
        DRGGroup('F02', '自然分娩', 29.2, 78.0, 227.76),
        DRGGroup('G01', '肾功能不全', 52.0, 92.0, 478.40),
        DRGGroup('G02', '尿路感染', 33.5, 70.0, 234.50),
    ],
    2025: [
        DRGGroup('A01', '急性阑尾炎', 29.5, 82.0, 241.90),
        DRGGroup('A02', '胆囊炎', 37.0, 90.0, 333.00),
        DRGGroup('A03', '肺炎', 45.0, 78.0, 351.00),
        DRGGroup('A04', '心力衰竭', 58.0, 102.0, 591.60),
        DRGGroup('A05', '脑梗死', 51.0, 96.0, 489.60),
        DRGGroup('B01', '冠心病', 55.0, 94.0, 517.00),
        DRGGroup('B02', '心律失常', 41.0, 88.0, 360.80),
        DRGGroup('B03', '高血压', 27.0, 74.0, 199.80),
        DRGGroup('C01', '糖尿病', 32.0, 70.0, 224.00),
        DRGGroup('C02', '甲状腺疾病', 24.2, 76.0, 183.92),
        DRGGroup('D01', '胃癌根治术', 73.0, 118.0, 861.40),
        DRGGroup('D02', '结肠癌手术', 76.5, 112.0, 856.80),
        DRGGroup('D03', '乳腺癌手术', 70.0, 115.0, 805.00),
        DRGGroup('E01', '髋关节置换', 84.0, 128.0, 1075.20),
        DRGGroup('E02', '膝关节置换', 88.0, 126.0, 1108.80),
        DRGGroup('E03', '骨折复位', 41.0, 86.0, 352.60),
        DRGGroup('F01', '剖宫产', 48.0, 94.0, 451.20),
        DRGGroup('F02', '自然分娩', 29.8, 84.0, 250.32),
        DRGGroup('G01', '肾功能不全', 53.0, 98.0, 519.40),
        DRGGroup('G02', '尿路感染', 34.2, 76.0, 259.92),
    ],
}


def print_exchange_rate_table(rates: Dict[int, float], base_year: int) -> None:
    """打印汇率表到控制台"""
    print("\n" + "="*60)
    print("DRG分值汇率指数")
    print("="*60)
    print(f"{'年份':<8} {'汇率指数':<12} {'环比变化':<12} {'基准偏离':<12}")
    print("-"*60)

    prev_rate = None
    for year in sorted(rates.keys()):
        rate = rates[year]
        yoy = ""
        deviation = rate - 100

        if prev_rate is not None and prev_rate != 0:
            yoy_change = (rate - prev_rate) / prev_rate * 100
            yoy = f"{yoy_change:+.2f}%"

        marker = " [基准]" if year == base_year else ""
        print(f"{year:<8} {rate:>8.2f}    {yoy:<12} {deviation:>+8.2f}%{marker}")
        prev_rate = rate


def print_pnl_summary(pnl) -> None:
    """打印P&L摘要"""
    print("\n" + "="*60)
    print("P&L损益摘要")
    print("="*60)
    print(f"总收益变化: {pnl.total_change:+.2f} 万元")
    print(f"  - 量贡献:   {pnl.volume_contribution:+.2f} 万元")
    print(f"  - 价贡献:   {pnl.price_contribution:+.2f} 万元")
    print(f"  - 交互效应: {pnl.interaction_effect:+.2f} 万元")


def print_top_contributors(top_gainers, top_losers) -> None:
    """打印TOP贡献病组"""
    print("\n" + "="*60)
    print("TOP贡献病组")
    print("="*60)

    print("\n正贡献TOP10:")
    if len(top_gainers) > 0:
        print(f"{'DRG编码':<10} {'名称':<15} {'变化(万)':<12} {'量贡献':<10} {'价贡献':<10}")
        print("-"*60)
        for _, row in top_gainers.head(10).iterrows():
            print(f"{row['DRG编码']:<10} {row['DRG名称']:<15} {row['收入变化(万)']:>+10.2f}   {row['量贡献(万)']:>+8.2f}   {row['价贡献(万)']:>+8.2f}")

    print("\n负贡献TOP10:")
    if len(top_losers) > 0:
        print(f"{'DRG编码':<10} {'名称':<15} {'变化(万)':<12} {'量贡献':<10} {'价贡献':<10}")
        print("-"*60)
        for _, row in top_losers.head(10).iterrows():
            print(f"{row['DRG编码']:<10} {row['DRG名称']:<15} {row['收入变化(万)']:>+10.2f}   {row['量贡献(万)']:>+8.2f}   {row['价贡献(万)']:>+8.2f}")


def run_analysis(data: Dict[int, List[DRGGroup]],
                base_year: int,
                output_dir: str,
                output_format: str = 'html',
                report_name: str = None,
                single_file: bool = False) -> None:
    """
    运行分析

    Args:
        data: 数据
        base_year: 基准年份
        output_dir: 输出目录
        output_format: html/console/all
        report_name: 自定义报告文件名（仅html模式有效），默认为 drg_exchange_rate_report.html
        single_file: 是否生成单文件HTML（图片以base64嵌入）
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 计算汇率
    exchange_rates = calculate_exchange_rates(data, base_year)

    # 获取多年份P&L
    multi_year_pnl = calculate_multi_year_pnl(data, base_year)

    # 获取最新两年的P&L分解
    years = sorted(data.keys())
    if len(years) >= 2:
        baseline_year = years[-2]
        current_year = years[-1]
    else:
        baseline_year = years[0]
        current_year = years[0]

    baseline_data = {baseline_year: data[baseline_year]}
    current_data = {current_year: data[current_year]}

    pnl_result = decompose_pnl(baseline_data, current_data)
    drg_details = get_drg_pnl_details(baseline_data, current_data)
    top_gainers, top_losers = get_top_contributors(drg_details)

    # 敏感性分析
    sensitivity_df = sensitivity_analysis(data, current_year)

    if output_format in ('html', 'all'):
        # P&L图表
        pnl_by_year = {y: (v['量贡献'], v['价贡献']) for y, v in multi_year_pnl.items()}

        if single_file:
            # 单文件模式：生成base64图片
            chart_path = None
            pnl_chart_path = None
            exchange_rate_chart_base64 = plot_exchange_rate_trend(exchange_rates)
            pnl_chart_base64 = plot_pnl_breakdown(pnl_by_year)
        else:
            # 文件模式：保存图片到文件
            chart_path = output_path / 'exchange_rate_trend.png'
            pnl_chart_path = output_path / 'pnl_breakdown.png'
            plot_exchange_rate_trend(exchange_rates, str(chart_path))
            plot_pnl_breakdown(pnl_by_year, str(pnl_chart_path))
            exchange_rate_chart_base64 = None
            pnl_chart_base64 = None

        # 生成HTML报告
        report_filename = report_name if report_name else 'drg_exchange_rate_report.html'
        if single_file:
            report_filename = report_filename.replace('.html', '_single.html')
        report_path = output_path / report_filename
        generate_html_report(
            exchange_rates=exchange_rates,
            pnl_result=pnl_result,
            drg_details=drg_details,
            top_gainers=top_gainers,
            top_losers=top_losers,
            base_year=base_year,
            output_path=str(report_path),
            exchange_rate_chart_path=str(chart_path) if chart_path else None,
            pnl_chart_path=str(pnl_chart_path) if pnl_chart_path else None,
            sensitivity_df=sensitivity_df,
            single_file=single_file,
            exchange_rate_chart_base64=exchange_rate_chart_base64,
            pnl_chart_base64=pnl_chart_base64
        )
        print(f"\n报告已生成: {report_path}")

    if output_format in ('console', 'all'):
        print_exchange_rate_table(exchange_rates, base_year)
        print_pnl_summary(pnl_result)
        print_top_contributors(top_gainers, top_losers)

        # 敏感性分析
        print("\n" + "="*60)
        print("汇率敏感性分析（基准年 vs 目标年）")
        print("="*60)
        print(sensitivity_df.to_string(index=False))


def main():
    parser = argparse.ArgumentParser(
        description='DRG分值汇率波动损益表 - 帮助医院管理者理解年度清算结果中量贡献与价贡献的分离分析'
    )
    parser.add_argument('--input', '-i', type=str,
                       help='输入CSV/Excel文件路径')
    parser.add_argument('--output', '-o', type=str, default='./output',
                       help='输出目录路径（默认 ./output）')
    parser.add_argument('--base-year', '-b', type=int,
                       help='基准年份（默认数据中最早年份）')
    parser.add_argument('--format', '-f', type=str, choices=['html', 'console', 'all'],
                       default='html', help='输出格式（默认 html）')
    parser.add_argument('--demo', action='store_true',
                       help='使用内置示例数据运行演示')
    parser.add_argument('--year-range', type=str, default=None,
                       help='分析年份范围，格式：起始年份-结束年份，如 2023-2025')
    parser.add_argument('--single-file', action='store_true',
                       help='生成单文件HTML（图片以base64嵌入，可作为单一文件分享）')

    args = parser.parse_args()

    # Demo模式
    report_name = None  # 默认报告文件名
    if args.demo:
        data = DEMO_DATA
        base_year = 2022
        report_name = 'demo_report.html'  # Demo模式使用专属报告名
        print("使用内置示例数据（2022-2025年）进行演示...")
    elif args.input:
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"错误: 文件不存在 {args.input}")
            sys.exit(1)

        if input_path.suffix.lower() == '.csv':
            data = load_csv(str(input_path))
        elif input_path.suffix.lower() in ('.xlsx', '.xls'):
            data = load_excel(str(input_path))
        else:
            print("错误: 不支持的文件格式，请使用 CSV 或 Excel 文件")
            sys.exit(1)

        base_year = args.base_year if args.base_year else min(data.keys())
    else:
        print("错误: 请指定 --input 文件或使用 --demo 模式")
        parser.print_help()
        sys.exit(1)

    if base_year not in data:
        print(f"错误: 基准年份 {base_year} 不在数据中")
        print(f"可用年份: {sorted(data.keys())}")
        sys.exit(1)

    # 年份范围过滤
    if args.year_range:
        try:
            start_year, end_year = map(int, args.year_range.split('-'))
            filtered_data = {y: data[y] for y in data.keys() if start_year <= y <= end_year}
            if not filtered_data:
                print(f"错误: 年份范围 {args.year_range} 内无数据")
                print(f"可用年份: {sorted(data.keys())}")
                sys.exit(1)
            # 确保基准年仍在过滤后的数据中
            if base_year not in filtered_data:
                print(f"错误: 基准年份 {base_year} 不在指定范围 {args.year_range} 内")
                sys.exit(1)
            data = filtered_data
            print(f"分析年份范围: {start_year}-{end_year}，共 {len(data)} 个年份")
        except ValueError:
            print("错误: 年份范围格式错误，请使用 起始年份-结束年份，如 2023-2025")
            sys.exit(1)

    run_analysis(data, base_year, args.output, args.format, report_name, single_file=args.single_file)


if __name__ == '__main__':
    main()
