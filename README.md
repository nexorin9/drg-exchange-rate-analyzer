# DRG分值汇率波动损益表

将DRG/DIP分值的年度单价变化比作"分值汇率"波动，帮助医院管理者理解年度清算结果中"量贡献"与"价贡献"的分离分析。

## 项目简介

本工具输入多年份结算数据，输出分值汇率变化损益表和HTML可视化报告，帮助医院管理者：

- 理解年度清算结果中"量贡献"与"价贡献"的分离分析
- 将DRG/DIP分值的年度单价变化比作"分值汇率"波动
- 识别汇率升值/贬值年份
- 分析病组级别的收益变化明细

## 技术栈

- Python 3.10+
- pandas - 数据处理
- matplotlib - 可视化
- openpyxl - Excel 支持

## 安装

```bash
pip install -e .
```

## 使用方法

### Demo 模式（使用内置示例数据）

```bash
drg-exchange-rate --demo
```

### 指定数据文件分析

```bash
drg-exchange-rate --input data/sample_settlement.csv --output ./output --base-year 2022
```

### 指定年份范围分析

```bash
# 分析 2023-2025 年的数据，以 2022 年为基准
drg-exchange-rate --input data/sample_settlement.csv --year-range 2023-2025 --base-year 2022
```

### 输出格式

```bash
# 仅输出 HTML 报告
drg-exchange-rate --input data/sample_settlement.csv --format html

# 仅输出控制台摘要
drg-exchange-rate --input data/sample_settlement.csv --format console

# 同时输出 HTML 和控制台
drg-exchange-rate --input data/sample_settlement.csv --format all
```

### 单文件 HTML 模式（图片内嵌）

```bash
# 生成包含内嵌图片的单文件 HTML，可直接作为附件分享
drg-exchange-rate --input data/sample_settlement.csv --single-file
```

### 完整参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--input`, `-i` | 输入 CSV/Excel 文件路径 | 必选 |
| `--output`, `-o` | 输出目录路径 | `./output` |
| `--base-year`, `-b` | 基准年份（汇率=100的年份） | 数据最早年份 |
| `--format`, `-f` | 输出格式：`html`/`console`/`all` | `html` |
| `--year-range` | 分析年份范围，格式：`起始年-结束年` | 全部年份 |
| `--single-file` | 生成单文件 HTML（图片 base64 内嵌） | 否 |
| `--demo` | 使用内置示例数据运行 | 否 |

## 数据格式

输入 CSV/Excel 文件，包含以下列：

| 列名 | 说明 |
|------|------|
| 年份 | 数据年份（整数） |
| DRG编码 | DRG病组代码 |
| DRG名称 | DRG病组名称 |
| 分值 | 该病组的权重分值 |
| 单价(元) | 该病组当年单价（元/分） |
| 医院收入(万元) | 医院实际收入（万元） |

**示例 CSV 片段：**

```csv
年份,DRG编码,DRG名称,分值,单价(元),医院收入(万元)
2022,FB11,急性心肌梗死伴支架植入,28.5,108.5,309.2
2022,FB13,急性心肌梗死不伴支架植入,18.2,95.3,173.4
2022,GD11,胃癌根治术,45.2,125.8,568.7
2023,FB11,急性心肌梗死伴支架植入,28.8,105.2,303.0
2023,GD11,胃癌根治术,45.5,122.5,557.4
```

**数据要求：**
- 年份列用于区分不同结算年度
- 同一病组在不同年份的 DRG 编码应保持一致
- 至少需要 2 个年份的数据才能进行量价分解分析
- 支持 CSV 和 Excel（.xlsx/.xls）格式

## 输出文件

### HTML 报告结构

运行后生成 `drg_exchange_rate_report.html`，包含以下模块：

1. **年度汇率卡片**
   - 各年份汇率指数（基准年=100）
   - 环比变化百分比
   - 颜色标识升贬值（升值绿色/贬值红色）

2. **汇率趋势图**
   - 折线图展示多年份汇率指数变化
   - 基准线（100）虚线标注

3. **P&L 损益摘要**
   - 总收益变化金额
   - 量贡献（分值变化带来的收入变化）
   - 价贡献（汇率变化带来的收入变化）
   - 交互效应

4. **TOP 贡献病组**
   - 正贡献 TOP10（收入增长最多的病组）
   - 负贡献 TOP10（收入下降最多的病组）

5. **病组明细表**
   - 可排序的完整病组收益分解
   - 包含基准收入、当前收入、变化量、量价贡献

6. **敏感性分析**
   - 汇率 ±5% / ±10% 波动情景下的收入影响

### 输出文件清单

| 文件 | 说明 |
|------|------|
| `drg_exchange_rate_report.html` | 完整 HTML 分析报告 |
| `exchange_rate_trend.png` | 汇率趋势折线图 |
| `pnl_breakdown.png` | P&L 堆叠柱状图 |
| `_single.html` 后缀 | 单文件版本（图片 base64 内嵌） |

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
