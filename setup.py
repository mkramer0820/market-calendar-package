from setuptools import setup, find_packages
import os

# Read the contents of README file
this_directory = os.path.abspath(os.path.dirname(__file__))
try:
    with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
        long_description = f.read()
except FileNotFoundError:
    long_description = "A comprehensive market business day calculator for bond and equity markets"

# Read version from version.py
version = {}
with open(os.path.join(this_directory, 'market_calendar', 'version.py')) as f:
    exec(f.read(), version)

setup(
    name="market-calendar-calculator",
    version=version['__version__'],
    description="A comprehensive market business day calculator for bond and equity markets",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/mkramer0820/market-calendar-package",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "python-dateutil>=2.8.0",
        "holidays>=0.25",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=22.0",
            "flake8>=4.0",
        ],
    },
    keywords="market calendar business days trading settlement holidays finance",
    project_urls={
        "Bug Reports": "https://github.com/mkramer0820/market-calendar-package/issues",
        "Source": "https://github.com/mkramer0820/market-calendar-package",
    },
)
