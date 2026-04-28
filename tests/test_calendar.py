import pytest
import datetime
from market_calendar import MarketBusinessDayCalculator


class TestMarketBusinessDayCalculator:
    
    def test_init(self):
        """Test calculator initialization."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        assert cal.market_type == 'equity'
        
        cal_bond = MarketBusinessDayCalculator(market_type='bond')
        assert cal_bond.market_type == 'bond'
        
        # Test invalid market type
        with pytest.raises(ValueError):
            MarketBusinessDayCalculator(market_type='invalid')
    
    def test_date_conversion(self):
        """Test various date input formats."""
        cal = MarketBusinessDayCalculator()
        
        # Test string formats
        date1 = cal._convert_to_date('2024-07-04')
        date2 = cal._convert_to_date('07/04/2024')
        date3 = cal._convert_to_date('20240704')
        expected = datetime.date(2024, 7, 4)
        
        assert date1 == expected
        assert date2 == expected
        assert date3 == expected
        
        # Test datetime object
        dt = datetime.datetime(2024, 7, 4, 10, 30)
        date4 = cal._convert_to_date(dt)
        assert date4 == expected
        
        # Test date object (should pass through)
        date5 = cal._convert_to_date(expected)
        assert date5 == expected
    
    def test_year_conversion(self):
        """Test year input conversion."""
        cal = MarketBusinessDayCalculator()
        
        assert cal._convert_to_year(2024) == 2024
        assert cal._convert_to_year('2024') == 2024
        assert cal._convert_to_year(datetime.date(2024, 7, 4)) == 2024
        assert cal._convert_to_year(datetime.datetime(2024, 7, 4, 10, 30)) == 2024
    
    def test_holiday_observation_rules(self):
        """Test weekend holiday observation rules."""
        cal = MarketBusinessDayCalculator()
        
        # Saturday holiday -> observed Friday
        sat_holiday = datetime.date(2026, 7, 4)  # July 4, 2026 is Saturday
        observed_fri = cal._get_observed_holiday(sat_holiday)
        expected_fri = datetime.date(2026, 7, 3)  # Friday
        assert observed_fri == expected_fri
        
        # Sunday holiday -> observed Monday  
        sun_holiday = datetime.date(2027, 7, 4)  # July 4, 2027 is Sunday
        observed_mon = cal._get_observed_holiday(sun_holiday)
        expected_mon = datetime.date(2027, 7, 5)  # Monday
        assert observed_mon == expected_mon
        
        # Weekday holiday -> same day
        weekday_holiday = datetime.date(2025, 7, 4)  # July 4, 2025 is Friday
        observed_same = cal._get_observed_holiday(weekday_holiday)
        assert observed_same == weekday_holiday
    
    def test_is_market_holiday(self):
        """Test holiday detection."""
        cal_equity = MarketBusinessDayCalculator(market_type='equity')
        cal_bond = MarketBusinessDayCalculator(market_type='bond')
        
        # Independence Day 2024 (Thursday)
        july_4_2024 = datetime.date(2024, 7, 4)
        assert cal_equity.is_market_holiday(july_4_2024) == True
        assert cal_bond.is_market_holiday(july_4_2024) == True
        
        # Columbus Day 2024 (bond only)
        columbus_2024 = datetime.date(2024, 10, 14)  # 2nd Monday of October
        assert cal_equity.is_market_holiday(columbus_2024) == False
        assert cal_bond.is_market_holiday(columbus_2024) == True
        
        # Regular business day
        regular_day = datetime.date(2024, 7, 3)  # Wednesday
        assert cal_equity.is_market_holiday(regular_day) == False
        assert cal_bond.is_market_holiday(regular_day) == False
    
    def test_business_day_navigation(self):
        """Test previous/next business day functions."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # Test next business day from Wednesday -> Thursday
        wed = datetime.date(2024, 7, 3)
        thu = cal.get_next_business_day(wed)
        expected_fri = datetime.date(2024, 7, 5)  # Skip July 4th holiday
        assert thu == expected_fri
        
        # Test previous business day 
        fri = datetime.date(2024, 7, 5)  # Friday after July 4th
        prev = cal.get_previous_business_day(fri)
        expected_wed = datetime.date(2024, 7, 3)  # Skip July 4th holiday
        assert prev == expected_wed
    
    def test_settlement_dates(self):
        """Test settlement date calculations."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # T+1 settlement from July 3, 2024 (Wed) should skip July 4th
        trade_date = datetime.date(2024, 7, 3)
        settlement_t1 = cal.get_settlement_date(trade_date, days_to_settle=1)
        expected_t1 = datetime.date(2024, 7, 5)  # Friday
        assert settlement_t1 == expected_t1
        
        # T+2 settlement
        settlement_t2 = cal.get_settlement_date(trade_date, days_to_settle=2)
        expected_t2 = datetime.date(2024, 7, 8)  # Monday
        assert settlement_t2 == expected_t2
    
    def test_holiday_lists(self):
        """Test holiday list generation."""
        cal_equity = MarketBusinessDayCalculator(market_type='equity')
        cal_bond = MarketBusinessDayCalculator(market_type='bond')
        
        # Get holidays for 2024
        equity_holidays = cal_equity.holidays_for_year(2024)
        bond_holidays = cal_bond.holidays_for_year(2024)
        
        # Bond markets should have more holidays than equity
        assert len(bond_holidays) > len(equity_holidays)
        
        # All equity holidays should be in bond holidays
        for holiday in equity_holidays:
            assert holiday in bond_holidays
        
        # Check that we get reasonable number of holidays
        assert len(equity_holidays) >= 9  # At least 9 equity holidays
        assert len(bond_holidays) >= 11   # At least 11 bond holidays
    
    def test_trading_days_count(self):
        """Test trading day counting functions."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # Test total market days for 2024 (leap year)
        total_2024 = cal.get_total_market_days(2024)
        assert 250 <= total_2024 <= 254  # Typical range for trading days
        
        # Test trading days passed/left
        test_date = datetime.date(2024, 6, 15)
        days_passed = cal.get_trading_days_passed(test_date)
        days_left = cal.get_trading_days_left(test_date)
        
        assert days_passed > 0
        assert days_left > 0
        
        # Check if test date is a trading day
        is_trading_day = (test_date.weekday() < 5 and not cal.is_market_holiday(test_date))
        expected_total = days_passed + days_left + (1 if is_trading_day else 0)
        assert expected_total == total_2024
    
    def test_date_ranges(self):
        """Test date range functions."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # Get business days for July 2024
        july_days = cal.get_full_market_days_calendar('2024-07-01', '2024-07-31')
        
        # Should not include July 4th
        july_4 = datetime.date(2024, 7, 4)
        assert july_4 not in july_days
        
        # Should include July 3rd and 5th
        july_3 = datetime.date(2024, 7, 3)
        july_5 = datetime.date(2024, 7, 5)
        assert july_3 in july_days
        assert july_5 in july_days
        
        # Test holiday range
        holidays = cal.get_holidays_in_range('2024-07-01', '2024-07-31')
        assert july_4 in holidays
    
    def test_lookback_days(self):
        """Test lookback business days function."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # Look back 5 business days from July 10, 2024
        start_date = datetime.date(2024, 7, 10)  # Wednesday
        lookback_date = cal.look_back_business_days(start_date, 5)
        
        # Should skip July 4th and weekends
        # July 10 -> July 9 -> July 8 -> July 5 -> July 3 -> July 2
        expected = datetime.date(2024, 7, 2)  # Tuesday
        assert lookback_date == expected
    
    def test_string_inputs(self):
        """Test that string inputs work with decorators."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # Test with string date
        next_day = cal.get_next_business_day('2024-07-03')
        expected = datetime.date(2024, 7, 5)  # Skip July 4th
        assert next_day == expected
        
        # Test with string year
        holidays = cal.holidays_for_year('2024')
        assert len(holidays) >= 9
        
        # Test settlement with string
        settlement = cal.get_settlement_date('2024-07-03', days_to_settle=2)
        expected_settlement = datetime.date(2024, 7, 8)
        assert settlement == expected_settlement


# Integration tests
class TestMarketCalendarIntegration:
    
    def test_weekend_holiday_scenario_2026(self):
        """Test 2026 Independence Day weekend scenario."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # July 4, 2026 is Saturday, observed Friday July 3
        # Trade on Thursday July 2, next business day should be Monday July 6
        thursday = datetime.date(2026, 7, 2)
        next_day = cal.get_next_business_day(thursday)
        expected_monday = datetime.date(2026, 7, 6)
        assert next_day == expected_monday
        
        # Settlement T+1 from Thursday should be Monday
        settlement = cal.get_settlement_date(thursday, days_to_settle=1)
        assert settlement == expected_monday
    
    def test_weekend_holiday_scenario_2027(self):
        """Test 2027 Independence Day weekend scenario."""
        cal = MarketBusinessDayCalculator(market_type='equity')
        
        # July 4, 2027 is Sunday, observed Monday July 5
        # Trade on Friday July 2, T+1 should skip observed Monday, go to Tuesday July 6
        friday = datetime.date(2027, 7, 2)
        settlement = cal.get_settlement_date(friday, days_to_settle=1)
        expected_tuesday = datetime.date(2027, 7, 6)
        assert settlement == expected_tuesday
    
    def test_bond_vs_equity_differences(self):
        """Test differences between bond and equity calendars."""
        cal_equity = MarketBusinessDayCalculator(market_type='equity')
        cal_bond = MarketBusinessDayCalculator(market_type='bond')
        
        # Veterans Day - bond holiday but not equity
        veterans_day_2024 = datetime.date(2024, 11, 11)
        assert cal_equity.is_market_holiday(veterans_day_2024) == False
        assert cal_bond.is_market_holiday(veterans_day_2024) == True
        
        # Columbus Day - bond holiday but not equity  
        columbus_day_2024 = datetime.date(2024, 10, 14)
        assert cal_equity.is_market_holiday(columbus_day_2024) == False
        assert cal_bond.is_market_holiday(columbus_day_2024) == True


if __name__ == '__main__':
    pytest.main([__file__])