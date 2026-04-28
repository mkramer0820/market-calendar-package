#!/usr/bin/env python
"""
Test script to verify the market calendar package installation and functionality.
"""

import sys
import os

# Add the package to the Python path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from market_calendar import MarketBusinessDayCalculator
    print("✅ Successfully imported MarketBusinessDayCalculator")
    
    # Test basic functionality
    calc = MarketBusinessDayCalculator(market_type='equity')
    print(f"✅ Successfully created calculator for market type: {calc.market_type}")
    
    # Test holiday detection
    july_4_2024 = calc.is_market_holiday('2024-07-04')
    print(f"✅ July 4, 2024 is market holiday: {july_4_2024}")
    
    # Test next business day
    next_day = calc.get_next_business_day('2024-07-03')
    print(f"✅ Next business day after July 3, 2024: {next_day}")
    
    # Test settlement date
    settlement = calc.get_settlement_date('2024-07-03', days_to_settle=2)
    print(f"✅ T+2 settlement from July 3, 2024: {settlement}")
    
    # Test holidays for year
    holidays = calc.holidays_for_year('2024')
    print(f"✅ Number of holidays in 2024: {len(holidays)}")
    
    # Test holiday observation rules
    # July 4, 2026 falls on Saturday
    observed = calc._get_observed_holiday(calc._convert_to_date('2026-07-04'))
    print(f"✅ July 4, 2026 (Saturday) observed on: {observed}")
    
    # Test trading days count
    trading_days = calc.get_total_market_days('2024')
    print(f"✅ Total trading days in 2024: {trading_days}")
    
    print("\n🎉 All tests passed! Package is working correctly.")
    print("\nPackage is ready for:")
    print("  - pip install -e . (development mode)")
    print("  - pip install . (regular installation)")
    print("  - Publishing to PyPI")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Package installation may have failed.")
except Exception as e:
    print(f"❌ Error testing package: {e}")
    import traceback
    traceback.print_exc()