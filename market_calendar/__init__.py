"""
Market Calendar Calculator

A comprehensive Python package for calculating business days, settlement dates, and holiday schedules
for bond and equity markets.

License: MIT
"""

from .calendar_classes import MarketBusinessDayCalculator, format_date_outputs
from .version import __version__

__all__ = ['MarketBusinessDayCalculator', 'format_date_outputs', '__version__']

# Convenience imports
BusinessDayCalculator = MarketBusinessDayCalculator  # Backward compatibility alias
