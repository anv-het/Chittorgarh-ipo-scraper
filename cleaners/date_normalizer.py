"""
Date Normalizer Module
Utilities for parsing and normalizing date formats
"""

import re
from datetime import datetime, date
from typing import Optional, Union


# Common date formats
DATE_FORMATS = [
    '%a, %b %d, %Y',       # Fri, Dec 19, 2025
    '%B %d, %Y',           # December 19, 2025
    '%d %B %Y',            # 19 December 2025
    '%d %b %Y',            # 19 Dec 2025
    '%d-%m-%Y',            # 19-12-2025
    '%d/%m/%Y',            # 19/12/2025
    '%Y-%m-%d',            # 2025-12-19
    '%m/%d/%Y',            # 12/19/2025
    '%b %d, %Y',           # Dec 19, 2025
    '%d-%b-%Y',            # 19-Dec-2025
    '%d %b, %Y',           # 19 Dec, 2025
]


def parse_date(date_str: Optional[str]) -> Optional[str]:
    """
    Parse date string to ISO format (YYYY-MM-DD)
    
    Args:
        date_str: Date string in various formats
        
    Returns:
        Date in ISO format or None if parsing fails
    """
    if not date_str:
        return None
    
    date_str = date_str.strip()
    
    for fmt in DATE_FORMATS:
        try:
            parsed_date = datetime.strptime(date_str, fmt)
            return parsed_date.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    # Return original if no format matches
    return date_str


def parse_datetime(datetime_str: Optional[str]) -> Optional[str]:
    """
    Parse datetime string to ISO format (YYYY-MM-DDTHH:MM:SS)
    
    Args:
        datetime_str: Datetime string
        
    Returns:
        Datetime in ISO format or None if parsing fails
    """
    if not datetime_str:
        return None
    
    datetime_str = datetime_str.strip()
    
    datetime_formats = [
        '%B %d, %Y %I:%M:%S %p',   # February 4, 2026 1:59:23 PM
        '%d-%m-%Y %H:%M:%S',       # 04-02-2026 13:59:23
        '%Y-%m-%d %H:%M:%S',       # 2026-02-04 13:59:23
        '%d/%m/%Y %H:%M:%S',       # 04/02/2026 13:59:23
        '%Y-%m-%dT%H:%M:%S',       # 2026-02-04T13:59:23
    ]
    
    for fmt in datetime_formats:
        try:
            parsed = datetime.strptime(datetime_str, fmt)
            return parsed.strftime('%Y-%m-%dT%H:%M:%S')
        except ValueError:
            continue
    
    return datetime_str


def format_date(dt: Union[datetime, date, str], output_format: str = '%Y-%m-%d') -> Optional[str]:
    """
    Format date to specified format
    
    Args:
        dt: Date to format
        output_format: Output format string
        
    Returns:
        Formatted date string
    """
    if isinstance(dt, str):
        parsed = parse_date(dt)
        if parsed:
            try:
                dt = datetime.strptime(parsed, '%Y-%m-%d')
            except ValueError:
                return parsed
        else:
            return None
    
    if isinstance(dt, (datetime, date)):
        return dt.strftime(output_format)
    
    return None


def get_financial_year(dt: Union[datetime, date, str]) -> str:
    """
    Calculate Indian financial year (April-March)
    
    Args:
        dt: Date to calculate FY for
        
    Returns:
        Financial year string like "2024-25"
    """
    if isinstance(dt, str):
        parsed = parse_date(dt)
        if parsed:
            dt = datetime.strptime(parsed, '%Y-%m-%d')
        else:
            dt = datetime.now()
    
    year = dt.year
    month = dt.month
    
    if month >= 4:  # April or later
        return f"{year}-{str(year + 1)[2:]}"
    else:  # Before April
        return f"{year - 1}-{str(year)[2:]}"


def is_valid_date(date_str: str) -> bool:
    """
    Check if string is a valid date
    
    Args:
        date_str: String to check
        
    Returns:
        True if valid date
    """
    parsed = parse_date(date_str)
    if not parsed:
        return False
    
    try:
        datetime.strptime(parsed, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def date_diff_days(date1: str, date2: str) -> Optional[int]:
    """
    Calculate difference between two dates in days
    
    Args:
        date1: First date string
        date2: Second date string
        
    Returns:
        Number of days between dates
    """
    try:
        d1 = datetime.strptime(parse_date(date1), '%Y-%m-%d')
        d2 = datetime.strptime(parse_date(date2), '%Y-%m-%d')
        return (d2 - d1).days
    except (ValueError, TypeError):
        return None


def get_current_timestamp() -> str:
    """
    Get current timestamp in ISO format
    
    Returns:
        Current timestamp
    """
    return datetime.now().strftime('%Y-%m-%dT%H:%M:%S')


def get_current_date() -> str:
    """
    Get current date in ISO format
    
    Returns:
        Current date
    """
    return datetime.now().strftime('%Y-%m-%d')
