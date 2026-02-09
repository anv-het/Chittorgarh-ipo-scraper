"""
Amount Parser Module
Utilities for parsing currency and numeric values
"""

import re
from typing import Optional, Union
from decimal import Decimal, InvalidOperation


def parse_number(text: Optional[str]) -> Optional[Union[int, float]]:
    """
    Parse number from text, removing commas and handling common formats
    
    Args:
        text: Text containing a number
        
    Returns:
        Parsed number or None
    """
    if not text or text.strip() in ['-', '', 'N/A', 'NA', '--']:
        return None
    
    # Remove commas and whitespace
    cleaned = text.strip().replace(',', '').replace(' ', '')
    
    # Remove currency symbols
    cleaned = re.sub(r'[₹$€£¥]', '', cleaned)
    
    try:
        if '.' in cleaned:
            return float(cleaned)
        else:
            return int(cleaned)
    except ValueError:
        return None


def parse_amount_crore(text: Optional[str]) -> Optional[float]:
    """
    Parse amount in crores from text
    
    Args:
        text: Text like "₹123.45 Cr" or "123.45 crore"
        
    Returns:
        Amount in crores as float
    """
    if not text:
        return None
    
    # Remove currency symbol and clean
    text = re.sub(r'[₹$€£¥]', '', text).strip()
    
    # Extract number before Cr/crore
    match = re.search(r'([\d,.]+)\s*(?:cr|crore)?', text, re.IGNORECASE)
    if match:
        number_str = match.group(1).replace(',', '')
        try:
            return float(number_str)
        except ValueError:
            return None
    
    return None


def parse_amount_lakh(text: Optional[str]) -> Optional[float]:
    """
    Parse amount in lakhs from text
    
    Args:
        text: Text like "₹123.45 Lakh" or "123.45 lakh"
        
    Returns:
        Amount in lakhs as float
    """
    if not text:
        return None
    
    text = re.sub(r'[₹$€£¥]', '', text).strip()
    
    match = re.search(r'([\d,.]+)\s*(?:l|lakh)?', text, re.IGNORECASE)
    if match:
        number_str = match.group(1).replace(',', '')
        try:
            return float(number_str)
        except ValueError:
            return None
    
    return None


def parse_price(text: Optional[str]) -> Optional[float]:
    """
    Parse price value from text
    
    Args:
        text: Text like "₹123.45" or "Rs. 123"
        
    Returns:
        Price as float
    """
    if not text:
        return None
    
    # Remove currency symbols and 'Rs.'
    text = re.sub(r'[₹$€£¥]', '', text)
    text = re.sub(r'Rs\.?\s*', '', text, flags=re.IGNORECASE)
    
    # Extract number
    match = re.search(r'([\d,.]+)', text)
    if match:
        number_str = match.group(1).replace(',', '')
        try:
            return float(number_str)
        except ValueError:
            return None
    
    return None


def parse_price_band(text: Optional[str]) -> Optional[dict]:
    """
    Parse price band from text like "₹100-₹120"
    
    Args:
        text: Price band text
        
    Returns:
        Dictionary with 'min' and 'max' prices
    """
    if not text:
        return None
    
    # Clean text
    text = re.sub(r'[₹$€£¥]', '', text)
    text = re.sub(r'Rs\.?\s*', '', text, flags=re.IGNORECASE)
    
    # Match patterns like "100-120" or "100 to 120" or "100 - 120"
    match = re.search(r'([\d,.]+)\s*[-–to]+\s*([\d,.]+)', text, re.IGNORECASE)
    if match:
        try:
            min_price = float(match.group(1).replace(',', ''))
            max_price = float(match.group(2).replace(',', ''))
            return {
                'min': min_price,
                'max': max_price
            }
        except ValueError:
            return None
    
    # Single price
    single_match = re.search(r'([\d,.]+)', text)
    if single_match:
        try:
            price = float(single_match.group(1).replace(',', ''))
            return {
                'min': price,
                'max': price
            }
        except ValueError:
            return None
    
    return None


def parse_subscription_times(text: Optional[str]) -> Optional[float]:
    """
    Parse subscription multiplier from text like "2.5 times" or "2.5x"
    
    Args:
        text: Subscription text
        
    Returns:
        Subscription multiplier as float
    """
    if not text:
        return None
    
    match = re.search(r'([\d,.]+)\s*(?:times|x)', text, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1).replace(',', ''))
        except ValueError:
            return None
    
    # Just a number
    match = re.search(r'([\d,.]+)', text)
    if match:
        try:
            return float(match.group(1).replace(',', ''))
        except ValueError:
            return None
    
    return None


def parse_shares_count(text: Optional[str]) -> Optional[int]:
    """
    Parse share count from text
    
    Args:
        text: Text containing share count
        
    Returns:
        Share count as integer
    """
    if not text:
        return None
    
    # Remove commas and extract number
    cleaned = text.strip().replace(',', '')
    match = re.search(r'(\d+)', cleaned)
    if match:
        try:
            return int(match.group(1))
        except ValueError:
            return None
    
    return None


def format_indian_number(number: Union[int, float], decimal_places: int = 2) -> str:
    """
    Format number in Indian numbering system (lakhs, crores)
    
    Args:
        number: Number to format
        decimal_places: Number of decimal places
        
    Returns:
        Formatted string
    """
    if number is None:
        return "N/A"
    
    # Convert to string with proper decimal places
    if isinstance(number, float):
        number_str = f"{number:,.{decimal_places}f}"
    else:
        number_str = f"{number:,}"
    
    # Indian format: split at thousands, then every 2 digits
    parts = number_str.split('.')
    whole = parts[0].replace(',', '')
    
    # Format whole part in Indian system
    if len(whole) <= 3:
        formatted = whole
    else:
        # Last 3 digits
        formatted = whole[-3:]
        rest = whole[:-3]
        
        # Then every 2 digits
        while rest:
            if len(rest) > 2:
                formatted = rest[-2:] + ',' + formatted
                rest = rest[:-2]
            else:
                formatted = rest + ',' + formatted
                rest = ''
    
    # Add decimal part if exists
    if len(parts) > 1:
        formatted = formatted + '.' + parts[1]
    
    return formatted


def format_currency_inr(amount: Union[int, float], decimal_places: int = 2) -> str:
    """
    Format amount as Indian Rupees
    
    Args:
        amount: Amount to format
        decimal_places: Number of decimal places
        
    Returns:
        Formatted string with ₹ symbol
    """
    if amount is None:
        return "N/A"
    
    return f"₹{format_indian_number(amount, decimal_places)}"
