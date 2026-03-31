"""数据加载模块 - 支持 CSV 和 Excel 格式的多年份DRG结算数据"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class SettlementData:
    """结算数据容器"""
    year: int
    file_path: str = ""
    data: 'pd.DataFrame' = None


@dataclass
class DRGGroup:
    """DRG病组数据"""
    code: str          # 病组编码
    name: str          # 病组名称
    score: float       # 分值
    unit_price: float  # 单价（元）
    hospital_revenue: float  # 医院收入（万元）


@dataclass
class YearlySummary:
    """年度汇总数据"""
    year: int
    total_hospital_revenue: float  # 总医院收入（万元）
    avg_exchange_rate: float        # 平均汇率（加权）
    weighted_avg_score: float       # 加权平均分值


@dataclass
class PnLResult:
    """损益分析结果"""
    total_change: float           # 总收益变化（万元）
    volume_contribution: float     # 量贡献（万元）
    price_contribution: float      # 价贡献（万元）
    interaction_effect: float      # 交互效应（万元）
    details: List[Dict]            # 明细列表


class DataColumnMissingError(Exception):
    """数据列缺失异常"""
    pass


def load_csv(file_path: str) -> Dict[int, List[DRGGroup]]:
    """
    加载CSV数据文件

    Args:
        file_path: CSV文件路径

    Returns:
        Dict[int, List[DRGGroup]] - {年份: 病组列表}
    """
    import pandas as pd

    df = pd.read_csv(file_path)

    # 验证必要列
    required_columns = ['年份', 'DRG编码', 'DRG名称', '分值', '单价(元)', '医院收入(万元)']
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise DataColumnMissingError(f"缺少必要列: {missing}")

    # 统一年份为int
    df['年份'] = df['年份'].astype(int)

    # 按年份分组
    result: Dict[int, List[DRGGroup]] = {}
    for year, group in df.groupby('年份'):
        drg_groups = [
            DRGGroup(
                code=row['DRG编码'],
                name=row['DRG名称'],
                score=float(row['分值']),
                unit_price=float(row['单价(元)']),
                hospital_revenue=float(row['医院收入(万元)'])
            )
            for _, row in group.iterrows()
        ]
        result[year] = drg_groups

    return result


def load_excel(file_path: str, year_column: str = '年份') -> Dict[int, List[DRGGroup]]:
    """
    加载Excel数据文件（支持多年份Sheet）

    Args:
        file_path: Excel文件路径
        year_column: 年份列名

    Returns:
        Dict[int, List[DRGGroup]] - {年份: 病组列表}
    """
    import pandas as pd

    # 复用load_csv的验证逻辑：必要列
    required_columns = ['年份', 'DRG编码', 'DRG名称', '分值', '单价(元)', '医院收入(万元)']

    excel_file = pd.ExcelFile(file_path)
    result: Dict[int, List[DRGGroup]] = {}

    # 遍历所有Sheet
    for sheet_name in excel_file.sheet_names:
        df = pd.read_excel(excel_file, sheet_name=sheet_name)

        # 尝试从Sheet名提取年份（如"2022年"、"2022"）
        sheet_year: int | None = None
        import re
        year_match = re.search(r'(\d{4})', sheet_name)
        if year_match:
            sheet_year = int(year_match.group(1))

        # 如果Sheet名没有年份，则尝试从year_column列读取
        if sheet_year is None:
            if year_column not in df.columns:
                # 既没有Sheet名年份，也没有year_column，跳过该Sheet
                continue
            sheet_year = int(df[year_column].iloc[0])

        # 验证必要列（复用load_csv的验证逻辑）
        missing = [col for col in required_columns if col not in df.columns]
        if missing:
            raise DataColumnMissingError(f"Sheet '{sheet_name}' 缺少必要列: {missing}")

        # 统一年份为int
        df['年份'] = df['年份'].astype(int)

        # 按年份分组（同一Sheet内可能有多年的数据）
        for year, group in df.groupby('年份'):
            if year not in result:
                result[year] = []

            drg_groups = [
                DRGGroup(
                    code=row['DRG编码'],
                    name=row['DRG名称'],
                    score=float(row['分值']),
                    unit_price=float(row['单价(元)']),
                    hospital_revenue=float(row['医院收入(万元)'])
                )
                for _, row in group.iterrows()
            ]
            result[year].extend(drg_groups)

    return result


def get_yearly_summary(data: Dict[int, List[DRGGroup]]) -> Dict[int, YearlySummary]:
    """
    计算年度汇总数据

    Args:
        data: {年份: 病组列表}

    Returns:
        Dict[int, YearlySummary] - 年度汇总
    """
    summaries = {}

    for year, groups in data.items():
        total_revenue = sum(g.hospital_revenue for g in groups)
        total_score = sum(g.score * g.hospital_revenue for g in groups)
        total_weight = sum(g.hospital_revenue for g in groups)

        # 加权平均汇率 = Σ(单价×收入) / Σ收入
        weighted_rate = sum(g.unit_price * g.hospital_revenue for g in groups) / total_revenue if total_revenue > 0 else 0

        # 加权平均分值
        weighted_avg_score = total_score / total_weight if total_weight > 0 else 0

        summaries[year] = YearlySummary(
            year=year,
            total_hospital_revenue=total_revenue,
            avg_exchange_rate=weighted_rate,
            weighted_avg_score=weighted_avg_score
        )

    return summaries
