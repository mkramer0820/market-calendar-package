#!/usr/bin/env python
# coding: utf-8

import datetime
import holidays
from dateutil import easter
from functools import wraps

def convert_date_inputs(*param_names):
    """
    Decorator to automatically convert specified parameters to datetime.date objects.

    Args:
        *param_names: Names of parameters to convert to dates
    """
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            # Get function signature to map args to param names
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(self, *args, **kwargs)
            bound_args.apply_defaults()

            # Convert specified parameters
            for param_name in param_names:
                if param_name in bound_args.arguments:
                    value = bound_args.arguments[param_name]
                    if value is not None:  # Don't convert None values
                        bound_args.arguments[param_name] = self._convert_to_date(value)

            return func(**bound_args.arguments)
        return wrapper
    return decorator

def convert_year_inputs(*param_names):
    """
    Decorator to automatically convert specified parameters to integers (years).

    Args:
        *param_names: Names of parameters to convert to years
    """
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(self, *args, **kwargs)
            bound_args.apply_defaults()

            # Convert specified parameters
            for param_name in param_names:
                if param_name in bound_args.arguments:
                    value = bound_args.arguments[param_name]
                    if value is not None:
                        bound_args.arguments[param_name] = self._convert_to_year(value)

            return func(**bound_args.arguments)
        return wrapper
    return decorator

def format_date_outputs(date_format='%Y-%m-%d'):
    """
    Decorator to automatically format date outputs as strings.

    Useful for creating file names, formatted reports, and string-based date operations.

    Args:
        date_format (str): Format string for strftime. Default is '%Y-%m-%d'
            Common formats for financial applications:
            - '%Y%m%d': 20240704 (compact, good for filenames)
            - '%Y-%m-%d': 2024-07-04 (ISO standard)
            - '%m/%d/%Y': 07/04/2024 (US format)
            - '%Y%m%d_%H%M%S': 20240704_153045 (with timestamp)

    Returns:
        Decorator function that formats date/datetime objects to strings

    Example:
        @format_date_outputs('%Y%m%d')
        def get_report_filename_date(calc, date):
            return calc.get_previous_business_day(date)

        filename_date = get_report_filename_date(calc, '2024-07-04')
        # Returns: '20240703' as a string
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)

            # Handle lists of dates
            if isinstance(result, list):
                return [
                    date.strftime(date_format) if hasattr(date, 'strftime') else str(date)
                    for date in result
                ]
            # Handle single date
            elif hasattr(result, 'strftime'):
                return result.strftime(date_format)
            # Handle other types
            else:
                return str(result)

        return wrapper
    return decorator

class MarketBusinessDayCalculator:
    """
    A comprehensive calculator for market business days, holidays, and settlement dates.

    Supports both bond and equity market calendars with proper holiday observation rules.
    """

    def __init__(self, market_type='bond'):
        """
        Initialize the market business day calculator.

        Args:
            market_type (str): 'bond' or 'equity' - determines which holidays are observed
        """
        if market_type not in ['bond', 'equity']:
            raise ValueError("market_type must be 'bond' or 'equity'")
        self.market_type = market_type
        self.us_holidays = holidays.US()

    def _convert_to_date(self, date_input):
        """Convert various date input types to datetime.date object."""
        if isinstance(date_input, datetime.date):
            return date_input
        elif isinstance(date_input, datetime.datetime):
            return date_input.date()
        elif isinstance(date_input, str):
            # Try different string formats
            if len(date_input) == 8 and date_input.isdigit():  # YYYYMMDD format
                return datetime.datetime.strptime(date_input, '%Y%m%d').date()
            elif '-' in date_input:  # YYYY-MM-DD format
                return datetime.datetime.strptime(date_input, '%Y-%m-%d').date()
            elif '/' in date_input:  # MM/DD/YYYY format
                return datetime.datetime.strptime(date_input, '%m/%d/%Y').date()
            else:
                raise ValueError(f"Unsupported date string format: {date_input}")
        else:
            raise TypeError(f"Unsupported date type: {type(date_input)}")

    def _convert_to_year(self, year_input):
        """Convert various year input types to integer."""
        if isinstance(year_input, int):
            return year_input
        elif isinstance(year_input, str):
            return int(year_input)
        elif isinstance(year_input, (datetime.date, datetime.datetime)):
            return year_input.year
        else:
            raise TypeError(f"Unsupported year type: {type(year_input)}")

    def _get_observed_holiday(self, holiday_date):
        """
        Calculate the observed date for a holiday that falls on a weekend.

        Rules:
        - If holiday falls on Saturday: observed on Friday (day before)
        - If holiday falls on Sunday: observed on Monday (day after)
        - Otherwise: observed on the actual date
        """
        if holiday_date.weekday() == 5:  # Saturday
            return holiday_date - datetime.timedelta(days=1)  # Friday
        elif holiday_date.weekday() == 6:  # Sunday
            return holiday_date + datetime.timedelta(days=1)  # Monday
        else:
            return holiday_date  # Observed on actual date

    @convert_year_inputs('year')
    def _get_bond_market_holidays(self, year):
        bond_market_holidays = set()

        # New Year's Day
        new_years = datetime.date(year, 1, 1)
        bond_market_holidays.add(self._get_observed_holiday(new_years))

        # Martin Luther King Jr. Day (3rd Monday of January)
        mlk_day = self._get_nth_weekday_of_month(year, 1, 0, 3)  # 0=Monday
        bond_market_holidays.add(mlk_day)

        # Presidents' Day (3rd Monday of February)
        presidents_day = self._get_nth_weekday_of_month(year, 2, 0, 3)  # 0=Monday
        bond_market_holidays.add(presidents_day)

        # Good Friday (2 days before Easter Sunday)
        easter_sunday = easter.easter(year)
        good_friday = easter_sunday - datetime.timedelta(days=2)
        bond_market_holidays.add(good_friday)

        # Memorial Day (Last Monday of May)
        memorial_day = self._get_last_weekday_of_month(year, 5, 0)  # 0=Monday
        bond_market_holidays.add(memorial_day)

        # Juneteenth National Independence Day
        juneteenth = datetime.date(year, 6, 19)
        bond_market_holidays.add(self._get_observed_holiday(juneteenth))

        # Independence Day
        independence_day = datetime.date(year, 7, 4)
        bond_market_holidays.add(self._get_observed_holiday(independence_day))

        # Labor Day (1st Monday of September)
        labor_day = self._get_nth_weekday_of_month(year, 9, 0, 1)  # 0=Monday
        bond_market_holidays.add(labor_day)

        # Columbus Day (2nd Monday of October)
        columbus_day = self._get_nth_weekday_of_month(year, 10, 0, 2)  # 0=Monday
        bond_market_holidays.add(columbus_day)

        # Veterans Day
        veterans_day = datetime.date(year, 11, 11)
        bond_market_holidays.add(self._get_observed_holiday(veterans_day))

        # Thanksgiving Day (4th Thursday of November)
        thanksgiving_day = self._get_nth_weekday_of_month(year, 11, 3, 4)  # 3=Thursday
        bond_market_holidays.add(thanksgiving_day)

        # Christmas Day
        christmas = datetime.date(year, 12, 25)
        bond_market_holidays.add(self._get_observed_holiday(christmas))

        return bond_market_holidays

    @convert_year_inputs('year')
    def _get_equity_market_holidays(self, year):
        equity_market_holidays = set()

        # New Year's Day
        new_years = datetime.date(year, 1, 1)
        equity_market_holidays.add(self._get_observed_holiday(new_years))

        # Martin Luther King Jr. Day (3rd Monday of January)
        mlk_day = self._get_nth_weekday_of_month(year, 1, 0, 3)  # 0=Monday
        equity_market_holidays.add(mlk_day)

        # Presidents' Day/Washington's Birthday (3rd Monday of February)
        presidents_day = self._get_nth_weekday_of_month(year, 2, 0, 3)  # 0=Monday
        equity_market_holidays.add(presidents_day)

        # Good Friday (2 days before Easter Sunday)
        easter_sunday = easter.easter(year)
        good_friday = easter_sunday - datetime.timedelta(days=2)
        equity_market_holidays.add(good_friday)

        # Memorial Day (Last Monday of May)
        memorial_day = self._get_last_weekday_of_month(year, 5, 0)  # 0=Monday
        equity_market_holidays.add(memorial_day)

        # Juneteenth National Independence Day
        juneteenth = datetime.date(year, 6, 19)
        equity_market_holidays.add(self._get_observed_holiday(juneteenth))

        # Independence Day
        independence_day = datetime.date(year, 7, 4)
        equity_market_holidays.add(self._get_observed_holiday(independence_day))

        # Labor Day (1st Monday of September)
        labor_day = self._get_nth_weekday_of_month(year, 9, 0, 1)  # 0=Monday
        equity_market_holidays.add(labor_day)

        # Thanksgiving Day (4th Thursday of November)
        thanksgiving_day = self._get_nth_weekday_of_month(year, 11, 3, 4)  # 3=Thursday
        equity_market_holidays.add(thanksgiving_day)

        # Christmas Day
        christmas = datetime.date(year, 12, 25)
        equity_market_holidays.add(self._get_observed_holiday(christmas))

        return equity_market_holidays

    def _get_nth_weekday_of_month(self, year, month, weekday, n):
        """Return the date of the nth weekday in a given month and year."""
        first_day = datetime.date(year, month, 1)
        first_weekday = first_day.weekday()
        days_until_weekday = (weekday - first_weekday + 7) % 7
        first_occurrence = first_day + datetime.timedelta(days=days_until_weekday)
        nth_occurrence = first_occurrence + datetime.timedelta(weeks=n-1)
        return nth_occurrence

    def _get_last_weekday_of_month(self, year, month, weekday):
        """Return the date of the last weekday in a given month and year."""
        last_day = datetime.date(year, month + 1, 1) - datetime.timedelta(days=1)
        last_weekday = last_day.weekday()
        days_since_weekday = (last_weekday - weekday + 7) % 7
        last_occurrence = last_day - datetime.timedelta(days=days_since_weekday)
        return last_occurrence

    @convert_year_inputs('year')
    def _get_market_holidays(self, year):
        if self.market_type == 'bond':
            holidays = self._get_bond_market_holidays(year)
        elif self.market_type == 'equity':
            holidays = self._get_equity_market_holidays(year)
        else:
            raise ValueError(f"Unknown market type: {self.market_type}")

        # Store result for chaining and return sorted list
        result = sorted(list(holidays))
        self._last_result = result
        return self

    @convert_date_inputs('date')
    def get_previous_business_day(self, date=None):
        """Get the previous business day before the given date."""
        if date is None:
            date = datetime.date.today()
        previous_day = date - datetime.timedelta(days=1)
        while previous_day.weekday() >= 5 or self.is_market_holiday(previous_day):
            previous_day -= datetime.timedelta(days=1)
        return previous_day

    @convert_date_inputs('date')
    def look_back_business_days(self, date=None, days_to_look_back=1):
        """Look back a specified number of business days from the given date."""
        if date is None:
            date = datetime.date.today()
        look_back_date = date
        for _ in range(days_to_look_back):
            look_back_date = self.get_previous_business_day(look_back_date)
        return look_back_date

    @convert_date_inputs('date')
    def get_next_business_day(self, date=None):
        """Get the next business day after the given date."""
        if date is None:
            date = datetime.date.today()
        next_day = date + datetime.timedelta(days=1)
        while next_day.weekday() >= 5 or self.is_market_holiday(next_day):
            next_day += datetime.timedelta(days=1)
        return next_day

    @convert_date_inputs('date')
    def get_settlement_date(self, date=None, days_to_settle=1):
        """Calculate settlement date (T+N) from trade date."""
        if date is None:
            date = datetime.date.today()
        settlement_date = date
        for _ in range(days_to_settle):
            settlement_date = self.get_next_business_day(settlement_date)
        return settlement_date

    @convert_year_inputs('year')
    def get_total_market_days(self, year):
        """Get total number of trading days in a year."""
        total_days = 0
        current_date = datetime.date(year, 1, 1)
        end_date = datetime.date(year, 12, 31)
        while current_date <= end_date:
            if current_date.weekday() < 5 and not self.is_market_holiday(current_date):
                total_days += 1
            current_date += datetime.timedelta(days=1)
        return total_days

    @convert_date_inputs('date')
    def get_trading_days_passed(self, date=None):
        """Get number of trading days passed in the year up to the given date."""
        if date is None:
            date = datetime.date.today()
        days_passed = 0
        start_date = datetime.date(date.year, 1, 1)
        while start_date < date:
            if start_date.weekday() < 5 and not self.is_market_holiday(start_date):
                days_passed += 1
            start_date += datetime.timedelta(days=1)
        return days_passed

    @convert_date_inputs('date')
    def get_trading_days_left(self, date=None):
        """Get number of trading days remaining in the year from the given date."""
        if date is None:
            date = datetime.date.today()
        total_days = self.get_total_market_days(date.year)
        days_passed = self.get_trading_days_passed(date)
        return total_days - days_passed

    @convert_date_inputs('start_date', 'end_date')
    def get_full_market_days_calendar(self, start_date, end_date):
        """
        Return a list of all market business days within a specified date range.
        """
        business_days = []
        current_date = start_date
        while current_date <= end_date:
            if current_date.weekday() < 5 and not self.is_market_holiday(current_date):
                business_days.append(current_date)
            current_date += datetime.timedelta(days=1)
        return business_days

    def format_date_output(self, date_input, date_format='%Y-%m-%d'):
        """
        Format date output - can handle single dates or lists of dates.

        Args:
            date_input: Single datetime.date object or list of datetime.date objects
            date_format (str): Format string for strftime. Default is '%Y-%m-%d'
                Common formats:
                - '%Y-%m-%d': 2025-01-01
                - '%m/%d/%Y': 01/01/2025
                - '%d/%m/%Y': 01/01/2025 (European)
                - '%B %d, %Y': January 01, 2025
                - '%Y%m%d': 20250101 (compact)

        Returns:
            str or list: Formatted date string(s)
        """
        if isinstance(date_input, list):
            # Handle list of dates
            return [date.strftime(date_format) if hasattr(date, 'strftime') else str(date) for date in date_input]
        elif hasattr(date_input, 'strftime'):
            # Handle single date
            return date_input.strftime(date_format)
        else:
            # Handle other types by converting to string
            return str(date_input)

    def date_format(self, format_string='%Y-%m-%d'):
        """
        Format the last returned date result using the specified format.
        This method can be chained after any method that returns dates.

        Args:
            format_string (str): The format string for strftime. Default is '%Y-%m-%d'
                Common formats:
                - '%Y-%m-%d': 2025-01-01
                - '%m/%d/%Y': 01/01/2025
                - '%d/%m/%Y': 01/01/2025 (European)
                - '%B %d, %Y': January 01, 2025
                - '%Y%m%d': 20250101 (compact)

        Returns:
            list or str: Formatted date string(s)
        """
        if not hasattr(self, '_last_result'):
            raise ValueError("No date result to format. Call a date method first.")

        result = self._last_result

        if isinstance(result, list):
            return [date.strftime(format_string) if hasattr(date, 'strftime') else str(date) for date in result]
        elif hasattr(result, 'strftime'):
            return result.strftime(format_string)
        else:
            return str(result)

    def get_result(self):
        """
        Get the raw result from the last chained method call.

        Returns:
            The unformatted result (datetime objects)
        """
        if not hasattr(self, '_last_result'):
            raise ValueError("No result available. Call a date method first.")
        return self._last_result

    @convert_date_inputs('target_date')
    def calculate_lookback_days(self, target_date):
        """Calculate the number of business days between today and the given target date."""
        current_date = datetime.date.today()
        business_days = 0

        if target_date < current_date:
            # Counting backwards
            while target_date < current_date:
                current_date = self.get_previous_business_day(current_date)
                business_days -= 1
        elif target_date > current_date:
            # Counting forwards
            while target_date > current_date:
                current_date = self.get_next_business_day(current_date)
                business_days += 1

        return business_days

    @property
    def holidays_this_year(self):
        """Return the market holidays for the current year."""
        current_year = datetime.datetime.now().year
        return sorted(self._get_market_holidays(current_year))

    @convert_date_inputs('start_date', 'end_date')
    def get_holidays_in_range(self, start_date, end_date):
        """Return market holidays within a specified date range."""
        holidays_in_range = set()

        # Get holidays for all years in the range
        start_year = start_date.year
        end_year = end_date.year

        for year in range(start_year, end_year + 1):
            year_holidays = self._get_market_holidays(year)
            for holiday in year_holidays:
                if start_date <= holiday <= end_date:
                    holidays_in_range.add(holiday)

        return sorted(list(holidays_in_range))

    @convert_year_inputs('year')
    def holidays_for_year(self, year):
        """Return the market holidays for a specified year."""
        holidays = self._get_bond_market_holidays(year) if self.market_type == 'bond' else self._get_equity_market_holidays(year)
        result = sorted(list(holidays))
        self._last_result = result
        return self

    @convert_date_inputs('date')
    def is_market_holiday(self, date):
        """Check if a given date is a market holiday."""
        # Get all holidays for the year of the given date
        if self.market_type == 'bond':
            year_holidays = self._get_bond_market_holidays(date.year)
        elif self.market_type == 'equity':
            year_holidays = self._get_equity_market_holidays(date.year)
        else:
            raise ValueError(f"Unknown market type: {self.market_type}")

        return date in year_holidays
