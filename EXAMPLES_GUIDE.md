# Market Calendar Calculator - Examples Guide

## Overview

This package provides comprehensive market calendar functionality specifically designed for the securities industry (banks, asset managers, trading firms) with proper handling of bond and equity market differences.

## Quick Start

```python
from market_calendar import MarketBusinessDayCalculator

# Create calculator for equity or bond markets
calc = MarketBusinessDayCalculator(market_type='equity')

# Get next business day (skips weekends and holidays)
next_day = calc.get_next_business_day('2024-07-03')

# Calculate settlement dates (T+2)
settlement = calc.get_settlement_date('2024-07-03', days_to_settle=2)

# Get all business days in a range
days = calc.get_full_market_days_calendar('2024-07-01', '2024-07-31')
```

## Available Examples

### 1. **example_usage.py** - Basic Features
Basic demonstration of core functionality:
- Holiday detection
- Business day navigation
- Settlement calculations
- Date range operations
- Multiple date input formats

```bash
python example_usage.py
```

### 2. **example_formatting.py** - Date Formatting
Shows the `format_date_outputs` decorator for string formatting:
- Creating custom formatters
- Different date format patterns
- Method chaining with formatting

```bash
python example_formatting.py
```

### 3. **example_financial_data_processing.py** - Real-World Industry Usage ⭐
**Most comprehensive** - Shows real-world financial data processing patterns:
- Daily file processing workflows
- Settlement date tracking (T+2, T+3)
- Bond vs Equity market differences
- Batch processing and backfilling
- Month-end processing
- Data validation and reconciliation
- Standard file naming conventions
- Complete daily workflows

```bash
python example_financial_data_processing.py
```

## Key Features for Financial Data Processing

### File Naming with Market Dates

```python
from market_calendar import MarketBusinessDayCalculator, format_date_outputs

calc = MarketBusinessDayCalculator(market_type='equity')

# Generate filename-friendly date strings
@format_date_outputs('%Y%m%d')
def get_filename_date(calc, trade_date):
    return calc.get_previous_business_day(trade_date)

# Usage
filename_date = get_filename_date(calc, '2024-07-04')
# Returns: '20240703'

# Build file path
file_path = f"positions_{filename_date}.csv"
# Results in: 'positions_20240703.csv'
```

### Settlement Date Files

```python
# Calculate settlement dates for file organization
trade_date = '2024-07-03'

# T+2 settlement (standard for US equities)
settlement_date = calc.get_settlement_date(trade_date, days_to_settle=2)
# Returns: datetime.date(2024, 7, 8)

# Generate settlement file name
settlement_file = f"settlement_t2_{calc.format_date_output(settlement_date, '%Y%m%d')}.csv"
# Results in: 'settlement_t2_20240708.csv'
```

### Bond vs Equity Markets

```python
equity_calc = MarketBusinessDayCalculator(market_type='equity')
bond_calc = MarketBusinessDayCalculator(market_type='bond')

# Columbus Day - bond markets closed, equity markets open
columbus_day = '2024-10-14'

print(equity_calc.is_market_holiday(columbus_day))  # False (open)
print(bond_calc.is_market_holiday(columbus_day))    # True (closed)

# Impact on monthly processing
equity_days = len(equity_calc.get_full_market_days_calendar('2024-10-01', '2024-10-31'))
bond_days = len(bond_calc.get_full_market_days_calendar('2024-10-01', '2024-10-31'))

print(f"Equity: {equity_days} days, Bond: {bond_days} days")
# Output: Equity: 23 days, Bond: 22 days
```

### Batch Processing / Backfilling

```python
# Get all business days for batch processing
start_date = '2024-07-01'
end_date = '2024-07-31'

business_days = calc.get_full_market_days_calendar(start_date, end_date)

# Process each business day
for date in business_days:
    date_str = calc.format_date_output(date, '%Y%m%d')
    process_file(f"data_{date_str}.csv")
```

### Month-End Processing

```python
from calendar import monthrange

def get_month_end_business_day(calc, year, month):
    """Get last business day of the month"""
    last_day = monthrange(year, month)[1]
    last_calendar_date = datetime.date(year, month, last_day)

    # Walk backwards to find last business day
    current = last_calendar_date
    while current.month == month:
        if not calc.is_market_holiday(current) and current.weekday() < 5:
            return current
        current -= datetime.timedelta(days=1)

# Get June 2024 month-end
month_end = get_month_end_business_day(calc, 2024, 6)
# Returns: datetime.date(2024, 6, 28) (Friday)
```

### Data Validation

```python
# Validate all expected files exist for a month
year, month = 2024, 7
expected_dates = calc.get_full_market_days_calendar(
    f"{year}-{month:02d}-01",
    f"{year}-{month:02d}-31"
)

missing_files = []
for date in expected_dates:
    date_str = calc.format_date_output(date, '%Y%m%d')
    file_path = f"data/positions_{date_str}.csv"

    if not os.path.exists(file_path):
        missing_files.append(date_str)

if missing_files:
    print(f"Missing files for dates: {missing_files}")
```

## Common File Naming Patterns

| Pattern | Description | Example | Use Case |
|---------|-------------|---------|----------|
| `%Y%m%d` | Compact | `20240715` | Most common for filenames |
| `%Y-%m-%d` | ISO Standard | `2024-07-15` | Human-readable, sorting |
| `%Y/%m/%d` | Directory | `2024/07/15` | Folder structure |
| `%Y%m%d_%H%M%S` | With timestamp | `20240715_153045` | Intraday files |
| `%Y_Q{n}_M%m` | Quarter | `2024_Q3_M07` | Quarterly reports |

## Decorator Reference

### `@format_date_outputs(date_format)`

Automatically formats date outputs as strings:

```python
from market_calendar import format_date_outputs

@format_date_outputs('%Y%m%d')  # Compact format
def get_trade_file_date(calc, date):
    return calc.get_previous_business_day(date)

@format_date_outputs('%m/%d/%Y')  # US format
def get_report_date(calc, date):
    return calc.get_next_business_day(date)

# Usage
filename_date = get_trade_file_date(calc, '2024-07-04')
# Returns string: '20240703'
```

### `@convert_date_inputs(*param_names)`

Automatically converts date parameters (already applied to class methods):

```python
# Accepts strings, datetime objects, or date objects
calc.get_next_business_day('2024-07-03')
calc.get_next_business_day(datetime.date(2024, 7, 3))
calc.get_next_business_day('07/03/2024')  # MM/DD/YYYY
calc.get_next_business_day('20240703')     # YYYYMMDD
```

## Market Holidays

### Equity Markets (NYSE)
- New Year's Day
- Martin Luther King Jr. Day
- Presidents' Day
- Good Friday
- Memorial Day
- Juneteenth
- Independence Day
- Labor Day
- Thanksgiving
- Christmas

### Bond Markets (SIFMA)
**All equity holidays PLUS:**
- Columbus Day
- Veterans Day

## Best Practices

1. **Always use business day calculations** - Don't assume T+1 means tomorrow
2. **Check market type** - Bond and equity calendars differ
3. **Use compact date format for filenames** - `%Y%m%d` avoids OS issues
4. **Validate expected file dates** - Use `get_full_market_days_calendar()` for reconciliation
5. **Consider settlement dates** - T+2 for equities, T+1 for bonds
6. **Handle month-end** - Last calendar day may not be last business day
7. **Test around holidays** - Especially long weekends (July 4th, Memorial Day, etc.)

## Real-World Workflow Example

```python
# Daily automated processing script
import datetime
from market_calendar import MarketBusinessDayCalculator

def daily_data_processing():
    calc = MarketBusinessDayCalculator(market_type='equity')
    today = datetime.date.today()

    # Check if today is a business day
    if calc.is_market_holiday(today) or today.weekday() >= 5:
        print("No processing - not a business day")
        return

    # Process yesterday's data (T-1)
    trade_date = calc.get_previous_business_day(today)

    # Generate file names
    date_str = calc.format_date_output(trade_date, '%Y%m%d')

    files_to_process = [
        f"trades_{date_str}.csv",
        f"positions_{date_str}.csv",
        f"pnl_{date_str}.csv",
    ]

    # Process each file
    for file in files_to_process:
        process_file(file)

    # Calculate and save settlement data (T+2)
    settlement_date = calc.get_settlement_date(trade_date, 2)
    settlement_str = calc.format_date_output(settlement_date, '%Y%m%d')
    save_settlement_data(f"settlement_{settlement_str}.csv")

if __name__ == "__main__":
    daily_data_processing()
```

## Testing

```bash
# Run all examples
python example_usage.py
python example_formatting.py
python example_financial_data_processing.py

# Run unit tests
pytest tests/

# Install in development mode
pip install -e .
```

## Support

For issues, questions, or contributions:
- GitHub: https://github.com/mkramer0820/market-calendar-package
- Report issues at: https://github.com/mkramer0820/market-calendar-package/issues
