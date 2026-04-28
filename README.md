# Market Calendar Calculator

A comprehensive Python package for calculating business days, settlement dates, and holiday schedules for bond and equity markets.

## Features

- **Market-specific calendars**: Support for both bond and equity market holidays
- **Holiday observation rules**: Automatic handling when holidays fall on weekends
- **Flexible date inputs**: Accept strings, datetime objects, or date objects
- **Settlement calculations**: T+1, T+2, T+3, and custom settlement periods
- **Business day operations**: Previous/next business day calculations
- **Trading day counters**: Count trading days in ranges or years
- **Holiday utilities**: Get holidays for specific years or date ranges

## Installation

### From Source (Development)

```bash
# Clone or download the package
cd market_calendar_package

# Install in development mode
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

### Requirements

- Python 3.8+
- python-dateutil >= 2.8.0
- holidays >= 0.25

## Quick Start

```python
from market_calendar import MarketBusinessDayCalculator

# Create calculator for equity markets
calc = MarketBusinessDayCalculator(market_type='equity')

# Get next business day
next_day = calc.get_next_business_day('2024-07-03')
print(next_day)  # 2024-07-05 (skips July 4th holiday)

# Calculate settlement dates
settlement = calc.get_settlement_date('2024-07-03', days_to_settle=2)
print(settlement)  # T+2 settlement date

# Get market holidays for a year
holidays = calc.holidays_for_year('2024')
for holiday in holidays:
    print(holiday)

# Get all trading days in a range
trading_days = calc.get_full_market_days_calendar('2024-01-01', '2024-12-31')
print(f"Trading days in 2024: {len(trading_days)}")
```

## Market Types

### Equity Markets (`market_type='equity'`)
NYSE/NASDAQ equity market holidays:
- New Year's Day
- Martin Luther King Jr. Day
- Presidents' Day (Washington's Birthday)
- Good Friday
- Memorial Day
- Juneteenth National Independence Day
- Independence Day
- Labor Day
- Thanksgiving Day
- Christmas Day

### Bond Markets (`market_type='bond'`)
Bond market holidays (includes all equity holidays plus):
- Columbus Day
- Veterans Day

## Holiday Observation Rules

When holidays fall on weekends, they are automatically observed on the appropriate weekday:
- **Saturday holidays** → Observed on Friday
- **Sunday holidays** → Observed on Monday

```python
calc = MarketBusinessDayCalculator(market_type='equity')

# July 4, 2026 falls on Saturday
july_4_2026 = datetime.date(2026, 7, 4)
observed = calc._get_observed_holiday(july_4_2026)
print(observed)  # 2026-07-03 (Friday)
```

## API Reference

### Core Methods

#### `get_previous_business_day(date=None)`
Get the previous business day before the given date.

#### `get_next_business_day(date=None)`
Get the next business day after the given date.

#### `get_settlement_date(date=None, days_to_settle=1)`
Calculate settlement date (T+N) from trade date.

#### `is_market_holiday(date)`
Check if a given date is a market holiday.

### Calendar Methods

#### `holidays_for_year(year)`
Return all market holidays for a specified year.

#### `get_holidays_in_range(start_date, end_date)`
Return market holidays within a date range.

#### `get_full_market_days_calendar(start_date, end_date)`
Return all business days within a date range.

### Counting Methods

#### `get_total_market_days(year)`
Get total number of trading days in a year.

#### `get_trading_days_passed(date=None)`
Get number of trading days passed in the year up to the given date.

#### `get_trading_days_left(date=None)`
Get number of trading days remaining in the year.

#### `look_back_business_days(date=None, days_to_look_back=1)`
Look back a specified number of business days.

## Flexible Date Input

The package accepts multiple date formats:

```python
calc = MarketBusinessDayCalculator()

# All of these work:
calc.get_next_business_day('2024-07-03')      # YYYY-MM-DD
calc.get_next_business_day('07/03/2024')      # MM/DD/YYYY  
calc.get_next_business_day('20240703')        # YYYYMMDD
calc.get_next_business_day(datetime.date(2024, 7, 3))  # date object
calc.get_next_business_day(datetime.datetime(2024, 7, 3, 10, 30))  # datetime object
```

## Examples

### Settlement Date Calculation
```python
calc = MarketBusinessDayCalculator(market_type='equity')

# T+2 settlement for stock trade on July 3, 2024
trade_date = '2024-07-03'
settlement = calc.get_settlement_date(trade_date, days_to_settle=2)
print(f"Trade: {trade_date}, T+2 Settlement: {settlement}")
```

### Holiday Weekend Handling
```python
calc = MarketBusinessDayCalculator(market_type='bond')

# July 4, 2026 falls on Saturday, observed Friday July 3rd
# Trading Thursday July 2nd, what's the next business day?
thursday = '2026-07-02'
next_day = calc.get_next_business_day(thursday)
print(f"Next business day after {thursday}: {next_day}")  # Monday July 6th
```

### Annual Trading Calendar
```python
calc = MarketBusinessDayCalculator(market_type='equity')

year = 2024
total_days = calc.get_total_market_days(year)
holidays = calc.holidays_for_year(year)

print(f"Trading days in {year}: {total_days}")
print(f"Market holidays in {year}: {len(holidays)}")

# Monthly breakdown
for month in range(1, 13):
    start = f"{year}-{month:02d}-01"
    if month == 12:
        end = f"{year}-12-31"
    else:
        end = f"{year}-{month+1:02d}-01"
        end_date = datetime.datetime.strptime(end, '%Y-%m-%d').date()
        end = (end_date - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
    
    monthly_days = calc.get_full_market_days_calendar(start, end)
    print(f"  {calendar.month_name[month]}: {len(monthly_days)} trading days")
```

## Development

### Running Tests
```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=market_calendar
```

### Package Structure
```
market_calendar_package/
├── setup.py
├── README.md
├── requirements.txt
├── market_calendar/
│   ├── __init__.py
│   ├── calendar_classes.py
│   └── version.py
└── tests/
    ├── __init__.py
    └── test_calendar.py
```

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Changelog

### Version 1.0.0
- Initial release
- Support for bond and equity market calendars
- Holiday observation rules for weekends
- Flexible date input handling
- Comprehensive settlement and business day calculations