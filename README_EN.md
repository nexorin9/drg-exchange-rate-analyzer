# DRG Score Exchange Rate Fluctuation P&L Statement

Analogizing DRG/DIP score unit price changes across years as "score exchange rate" fluctuations, this tool helps hospital administrators understand the separation analysis of "volume contribution" vs "price contribution" in annual settlement results.

## Project Overview

This tool takes multi-year settlement data as input and outputs a score exchange rate fluctuation P&L statement with HTML visualization reports, helping hospital administrators:

- Understand the separation analysis of "volume contribution" vs "price contribution" in annual settlement results
- Analogize DRG/DIP score unit price changes across years as "score exchange rate" fluctuations
- Identify years of exchange rate appreciation/depreciation
- Analyze revenue change details at the DRG group level

## Tech Stack

- Python 3.10+
- pandas - Data processing
- matplotlib - Visualization
- openpyxl - Excel support

## Installation

```bash
pip install -e .
```

## Usage

### Demo Mode (Using Built-in Sample Data)

```bash
drg-exchange-rate --demo
```

### Analyze Specified Data File

```bash
drg-exchange-rate --input data/sample_settlement.csv --output ./output --base-year 2022
```

### Specify Year Range Analysis

```bash
# Analyze data from 2023-2025, with 2022 as base year
drg-exchange-rate --input data/sample_settlement.csv --year-range 2023-2025 --base-year 2022
```

### Output Format

```bash
# HTML report only
drg-exchange-rate --input data/sample_settlement.csv --format html

# Console summary only
drg-exchange-rate --input data/sample_settlement.csv --format console

# Both HTML and console
drg-exchange-rate --input data/sample_settlement.csv --format all
```

### Single-File HTML Mode (Embedded Images)

```bash
# Generate a single-file HTML with embedded base64 images, can be shared as an attachment
drg-exchange-rate --input data/sample_settlement.csv --single-file
```

### Full Parameter Reference

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input`, `-i` | Input CSV/Excel file path | Required |
| `--output`, `-o` | Output directory path | `./output` |
| `--base-year`, `-b` | Base year (year where exchange rate=100) | Earliest year in data |
| `--format`, `-f` | Output format: `html`/`console`/`all` | `html` |
| `--year-range` | Analysis year range, format: `start-end` | All years |
| `--single-file` | Generate single-file HTML (images base64 embedded) | No |
| `--demo` | Run with built-in sample data | No |

## Data Format

Input CSV/Excel file with the following columns:

| Column | Description |
|--------|-------------|
| 年份 (Year) | Data year (integer) |
| DRG编码 (DRG Code) | DRG group code |
| DRG名称 (DRG Name) | DRG group name |
| 分值 (Score) | Weight score for this group |
| 单价(元) (Unit Price, CNY) | Unit price for this group in the given year (CNY/score) |
| 医院收入(万元) (Hospital Revenue, 10K CNY) | Actual hospital revenue (in 10,000 CNY) |

**Sample CSV snippet:**

```csv
年份,DRG编码,DRG名称,分值,单价(元),医院收入(万元)
2022,FB11,Acute Myocardial Infarction with Stent Implantation,28.5,108.5,309.2
2022,FB13,Acute Myocardial Infarction without Stent Implantation,18.2,95.3,173.4
2022,GD11,Gastric Cancer Radical Surgery,45.2,125.8,568.7
2023,FB11,Acute Myocardial Infarction with Stent Implantation,28.8,105.2,303.0
2023,GD11,Gastric Cancer Radical Surgery,45.5,122.5,557.4
```

**Data Requirements:**
- Year column is used to distinguish different settlement years
- DRG codes for the same group should remain consistent across years
- At least 2 years of data are required for volume-price decomposition analysis
- Supports CSV and Excel (.xlsx/.xls) formats

## Output Files

### HTML Report Structure

After running, `drg_exchange_rate_report.html` is generated, containing the following modules:

1. **Annual Exchange Rate Cards**
   - Exchange rate index for each year (base year=100)
   - Month-over-month change percentage
   - Color coding for appreciation/depreciation (green for appreciation, red for depreciation)

2. **Exchange Rate Trend Chart**
   - Line chart showing multi-year exchange rate index changes
   - Base line (100) marked with dashed line

3. **P&L Summary**
   - Total revenue change amount
   - Volume contribution (revenue change caused by score changes)
   - Price contribution (revenue change caused by exchange rate changes)
   - Interaction effect

4. **Top Contributing DRG Groups**
   - Top 10 positive contributors (groups with highest revenue increase)
   - Top 10 negative contributors (groups with highest revenue decrease)

5. **DRG Group Detail Table**
   - Sortable complete DRG group revenue decomposition
   - Includes base revenue, current revenue, change amount, volume and price contributions

6. **Sensitivity Analysis**
   - Revenue impact under exchange rate ±5% / ±10% fluctuation scenarios

### Output File List

| File | Description |
|------|-------------|
| `drg_exchange_rate_report.html` | Complete HTML analysis report |
| `exchange_rate_trend.png` | Exchange rate trend line chart |
| `pnl_breakdown.png` | P&L stacked bar chart |
| `_single.html` suffix | Single-file version (images base64 embedded) |

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
