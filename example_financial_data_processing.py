#!/usr/bin/env python
"""
Comprehensive Example: Financial Data Processing with Market Calendars

This example demonstrates real-world usage patterns for securities industry applications:
- Daily data file processing
- Report generation with proper business day logic
- File naming conventions using market dates
- Handling bond vs equity market differences
- Data validation and reconciliation workflows
"""

from market_calendar import MarketBusinessDayCalculator, format_date_outputs
import datetime
from pathlib import Path


class FinancialDataProcessor:
    """
    Example class showing how to use market calendars for daily data processing.
    Common in banks, asset managers, and trading firms.
    """

    def __init__(self, market_type='equity', data_root='./data'):
        self.calc = MarketBusinessDayCalculator(market_type=market_type)
        self.data_root = Path(data_root)
        self.market_type = market_type

    @format_date_outputs('%Y%m%d')
    def get_trade_date_filename(self, trade_date):
        """Generate trade date filename in YYYYMMDD format."""
        return self.calc._convert_to_date(trade_date)

    @format_date_outputs('%Y%m%d')
    def get_settlement_date_filename(self, trade_date, settlement_days=2):
        """Generate settlement date filename (T+N)."""
        return self.calc.get_settlement_date(trade_date, settlement_days)

    def generate_daily_file_paths(self, trade_date, file_type='positions'):
        """
        Generate standard file paths for daily processing.

        Example paths:
        - ./data/equity/positions/20240703/positions_20240703.csv
        - ./data/bond/trades/20240703/trades_20240703.csv
        """
        date_str = self.get_trade_date_filename(trade_date)

        return {
            'positions': self.data_root / self.market_type / 'positions' / date_str / f'positions_{date_str}.csv',
            'trades': self.data_root / self.market_type / 'trades' / date_str / f'trades_{date_str}.csv',
            'pnl': self.data_root / self.market_type / 'pnl' / date_str / f'pnl_{date_str}.csv',
            'risk': self.data_root / self.market_type / 'risk' / date_str / f'risk_metrics_{date_str}.csv',
            'settlement': self.data_root / self.market_type / 'settlement' / date_str / f'settlement_{date_str}.csv',
        }.get(file_type)

    def get_batch_processing_dates(self, start_date, end_date):
        """
        Get all business days for batch processing.
        Useful for backfilling or reprocessing historical data.
        """
        return self.calc.get_full_market_days_calendar(start_date, end_date)

    def get_expected_file_dates(self, year, month):
        """
        Get all expected file dates for a month.
        Useful for data validation and reconciliation.
        """
        from calendar import monthrange
        last_day = monthrange(year, month)[1]
        start_date = f"{year}-{month:02d}-01"
        end_date = f"{year}-{month:02d}-{last_day}"

        return self.calc.get_full_market_days_calendar(start_date, end_date)

    def check_missing_files(self, year, month, file_type='positions'):
        """
        Identify missing data files for reconciliation.
        Returns list of dates where files are expected but might be missing.
        """
        expected_dates = self.get_expected_file_dates(year, month)
        missing = []

        for date in expected_dates:
            file_path = self.generate_daily_file_paths(date, file_type)
            if not file_path.exists():
                missing.append(date)

        return missing

    def get_month_end_processing_date(self, year, month):
        """
        Get the last business day of the month for month-end processing.
        Critical for financial reporting and reconciliation.
        """
        from calendar import monthrange
        last_day = monthrange(year, month)[1]
        last_calendar_date = datetime.date(year, month, last_day)

        # Walk backwards to find last business day
        current = last_calendar_date
        while current.month == month:
            if not self.calc.is_market_holiday(current) and current.weekday() < 5:
                return current
            current -= datetime.timedelta(days=1)

        return None


def demo_daily_file_processing():
    """Example 1: Daily Data File Processing"""
    print("\n" + "="*70)
    print("EXAMPLE 1: DAILY FILE PROCESSING FOR EQUITY MARKETS")
    print("="*70)

    processor = FinancialDataProcessor(market_type='equity')

    # Typical scenario: Processing yesterday's data today
    today = datetime.date.today()
    yesterday = processor.calc.get_previous_business_day(today)

    print(f"\nToday: {today}")
    print(f"Processing data for: {yesterday}")
    print(f"\nExpected file paths:")

    for file_type in ['positions', 'trades', 'pnl', 'risk']:
        path = processor.generate_daily_file_paths(yesterday, file_type)
        print(f"  {file_type:12}: {path}")


def demo_settlement_date_files():
    """Example 2: Settlement Date File Management"""
    print("\n" + "="*70)
    print("EXAMPLE 2: SETTLEMENT DATE TRACKING (T+2 for Equities)")
    print("="*70)

    processor = FinancialDataProcessor(market_type='equity')

    # Trade executed on Friday before July 4th weekend
    trade_date = '2024-07-03'  # Wednesday

    print(f"\nTrade Date: {trade_date}")

    for settlement_days in [0, 1, 2, 3]:
        settlement = processor.calc.get_settlement_date(trade_date, settlement_days)
        settlement_str = processor.get_settlement_date_filename(trade_date, settlement_days)
        file_path = processor.data_root / 'equity' / 'settlement' / settlement_str / f'settlement_t{settlement_days}_{settlement_str}.csv'

        print(f"  T+{settlement_days}: {settlement} -> {file_path.name}")


def demo_bond_vs_equity_differences():
    """Example 3: Bond vs Equity Market Differences"""
    print("\n" + "="*70)
    print("EXAMPLE 3: BOND VS EQUITY MARKET CALENDAR DIFFERENCES")
    print("="*70)

    equity_proc = FinancialDataProcessor(market_type='equity')
    bond_proc = FinancialDataProcessor(market_type='bond')

    # Columbus Day and Veterans Day - bond markets closed, equity open
    test_dates = [
        ('2024-10-14', 'Columbus Day'),
        ('2024-11-11', 'Veterans Day'),
    ]

    print("\nHoliday Impact on File Processing:")
    print(f"{'Date':<12} {'Holiday':<20} {'Equity Files':<15} {'Bond Files':<15}")
    print("-" * 70)

    for date_str, holiday_name in test_dates:
        equity_files = "YES" if not equity_proc.calc.is_market_holiday(date_str) else "NO"
        bond_files = "YES" if not bond_proc.calc.is_market_holiday(date_str) else "NO"

        print(f"{date_str:<12} {holiday_name:<20} {equity_files:<15} {bond_files:<15}")

    # Show impact on monthly file counts
    print("\n\nOctober 2024 Trading Days:")
    equity_days = len(equity_proc.get_expected_file_dates(2024, 10))
    bond_days = len(bond_proc.get_expected_file_dates(2024, 10))

    print(f"  Equity Market: {equity_days} trading days")
    print(f"  Bond Market: {bond_days} trading days")
    print(f"  Difference: {equity_days - bond_days} additional equity trading days")


def demo_batch_processing():
    """Example 4: Batch Processing and Backfilling"""
    print("\n" + "="*70)
    print("EXAMPLE 4: BATCH PROCESSING / BACKFILLING DATA")
    print("="*70)

    processor = FinancialDataProcessor(market_type='equity')

    # Backfill data for a week
    start_date = '2024-07-01'
    end_date = '2024-07-10'

    business_days = processor.get_batch_processing_dates(start_date, end_date)

    print(f"\nBackfilling data from {start_date} to {end_date}")
    print(f"Processing {len(business_days)} business days:")

    for date in business_days:
        date_str = processor.calc.format_date_output(date, '%Y%m%d')
        print(f"  {date} ({date.strftime('%A')}) -> File: positions_{date_str}.csv")


def demo_month_end_processing():
    """Example 5: Month-End Processing"""
    print("\n" + "="*70)
    print("EXAMPLE 5: MONTH-END PROCESSING")
    print("="*70)

    equity_proc = FinancialDataProcessor(market_type='equity')
    bond_proc = FinancialDataProcessor(market_type='bond')

    months = [
        (2024, 6, 'June'),
        (2024, 7, 'July'),
        (2024, 12, 'December'),
    ]

    print("\nMonth-End Business Days:")
    print(f"{'Month':<15} {'Equity Markets':<20} {'Bond Markets':<20}")
    print("-" * 70)

    for year, month, month_name in months:
        equity_month_end = equity_proc.get_month_end_processing_date(year, month)
        bond_month_end = bond_proc.get_month_end_processing_date(year, month)

        equity_str = equity_month_end.strftime('%Y-%m-%d (%A)')
        bond_str = bond_month_end.strftime('%Y-%m-%d (%A)')

        print(f"{month_name} {year:<7} {equity_str:<20} {bond_str:<20}")


def demo_data_validation():
    """Example 6: Data Validation and Reconciliation"""
    print("\n" + "="*70)
    print("EXAMPLE 6: DATA VALIDATION & RECONCILIATION")
    print("="*70)

    processor = FinancialDataProcessor(market_type='equity')

    # Check July 2024 for missing files
    print("\nJuly 2024 Expected Trading Days:")
    expected_dates = processor.get_expected_file_dates(2024, 7)

    print(f"  Total Expected: {len(expected_dates)} business days")
    print(f"  First Trading Day: {expected_dates[0]}")
    print(f"  Last Trading Day: {expected_dates[-1]}")

    # Show all expected file dates
    print(f"\n  All Expected File Dates:")
    for date in expected_dates:
        date_str = processor.calc.format_date_output(date, '%Y%m%d')
        day_name = date.strftime('%a')
        print(f"    {date_str} ({day_name})")


def demo_real_world_workflow():
    """Example 7: Complete Daily Processing Workflow"""
    print("\n" + "="*70)
    print("EXAMPLE 7: COMPLETE DAILY WORKFLOW")
    print("="*70)

    equity_proc = FinancialDataProcessor(market_type='equity')

    # Simulate today's processing
    today = datetime.date.today()

    print(f"\nDate: {today.strftime('%Y-%m-%d (%A)')}")

    # Step 1: Verify it's a business day
    if equity_proc.calc.is_market_holiday(today):
        print("  Status: HOLIDAY - No processing required")
        return
    elif today.weekday() >= 5:
        print("  Status: WEEKEND - No processing required")
        return
    else:
        print("  Status: BUSINESS DAY - Processing required")

    # Step 2: Identify processing dates
    trade_date = equity_proc.calc.get_previous_business_day(today)
    settlement_t2 = equity_proc.calc.get_settlement_date(trade_date, 2)

    print(f"\n  Processing Schedule:")
    print(f"    Trade Date (T): {trade_date}")
    print(f"    Settlement (T+2): {settlement_t2}")

    # Step 3: Generate file paths
    print(f"\n  Required Files:")
    for file_type in ['trades', 'positions', 'pnl']:
        path = equity_proc.generate_daily_file_paths(trade_date, file_type)
        print(f"    {path}")

    # Step 4: Check for upcoming holidays
    next_5_days = [today + datetime.timedelta(days=i) for i in range(1, 6)]
    upcoming_holidays = [d for d in next_5_days if equity_proc.calc.is_market_holiday(d)]

    if upcoming_holidays:
        print(f"\n  Upcoming Holidays (Next 5 Days):")
        for holiday in upcoming_holidays:
            print(f"    {holiday.strftime('%Y-%m-%d (%A)')}")
    else:
        print(f"\n  No holidays in next 5 business days")


def demo_file_naming_patterns():
    """Example 8: Standard File Naming Patterns"""
    print("\n" + "="*70)
    print("EXAMPLE 8: FILE NAMING CONVENTIONS FOR FINANCIAL DATA")
    print("="*70)

    processor = FinancialDataProcessor(market_type='equity')
    trade_date = '2024-07-15'

    # Different naming conventions used in industry
    patterns = [
        ('%Y%m%d', 'Compact (common)', '20240715'),
        ('%Y-%m-%d', 'ISO Standard', '2024-07-15'),
        ('%Y%m%d_%H%M%S', 'With Timestamp', '20240715_153000'),
        ('%Y/%m/%d', 'Directory Structure', '2024/07/15'),
        ('%Y_Q{}_M%m_D%d', 'Quarter Format', '2024_Q3_M07_D15'),
    ]

    print(f"\nTrade Date: {trade_date}")
    print(f"\nCommon File Naming Patterns:")
    print(f"{'Pattern':<25} {'Use Case':<20} {'Example':<30}")
    print("-" * 75)

    date_obj = processor.calc._convert_to_date(trade_date)

    for pattern, use_case, example in patterns:
        if 'Q{' in pattern:
            quarter = (date_obj.month - 1) // 3 + 1
            formatted = pattern.replace('Q{}', f'Q{quarter}')
            formatted = date_obj.strftime(formatted.replace('Q{}', f'Q{quarter}'))
        else:
            formatted = processor.calc.format_date_output(date_obj, pattern)

        print(f"{pattern:<25} {use_case:<20} {formatted:<30}")

    # Real-world examples
    print(f"\nReal-World File Examples:")
    examples = [
        f"equity_positions_{processor.get_trade_date_filename(trade_date)}.csv",
        f"bond_trades_{processor.get_trade_date_filename(trade_date)}.parquet",
        f"pnl_report_{processor.get_trade_date_filename(trade_date)}.xlsx",
        f"risk_metrics_{processor.get_trade_date_filename(trade_date)}.json",
        f"settlement_t2_{processor.get_settlement_date_filename(trade_date, 2)}.csv",
    ]

    for example in examples:
        print(f"  {example}")


def main():
    """Run all comprehensive examples"""

    print("\n" + "="*70)
    print(" COMPREHENSIVE FINANCIAL DATA PROCESSING EXAMPLES")
    print(" Market Calendar Calculator for Securities Industry")
    print("="*70)

    examples = [
        demo_daily_file_processing,
        demo_settlement_date_files,
        demo_bond_vs_equity_differences,
        demo_batch_processing,
        demo_month_end_processing,
        demo_data_validation,
        demo_file_naming_patterns,
        demo_real_world_workflow,
    ]

    for example_func in examples:
        try:
            example_func()
        except Exception as e:
            print(f"\nError in {example_func.__name__}: {e}")

    print("\n" + "="*70)
    print(" END OF EXAMPLES")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
