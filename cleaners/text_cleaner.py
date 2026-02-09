"""
Text Cleaner Module
Utilities for cleaning and normalizing text data
"""

import re
import html
from typing import Optional


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text by removing extra whitespace
    
    Args:
        text: Text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove non-printable characters
    text = ''.join(char if char.isprintable() or char in '\n\t' else ' ' for char in text)
    
    # Normalize whitespace
    return ' '.join(text.strip().split())


def clean_html_text(text: Optional[str]) -> str:
    """
    Clean HTML entities and tags from text
    
    Args:
        text: Text with potential HTML
        
    Returns:
        Clean plain text
    """
    if not text:
        return ""
    
    # Decode HTML entities
    text = html.unescape(text)
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    return clean_text(text)


def normalize_company_name(name: Optional[str]) -> str:
    """
    Normalize company name for consistency
    
    Args:
        name: Company name
        
    Returns:
        Normalized company name
    """
    if not name:
        return ""
    
    name = clean_text(name)
    
    # Remove common suffixes
    suffixes = [
        r'\s+Limited$',
        r'\s+Ltd\.?$',
        r'\s+Private\s+Limited$',
        r'\s+Pvt\.?\s*Ltd\.?$',
        r'\s+IPO$',
    ]
    
    for suffix in suffixes:
        name = re.sub(suffix, '', name, flags=re.IGNORECASE)
    
    return name.strip()


def slugify(text: Optional[str]) -> str:
    """
    Convert text to slug format (lowercase, hyphens)
    
    Args:
        text: Text to slugify
        
    Returns:
        Slugified text
    """
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Replace non-alphanumeric characters with hyphens
    text = re.sub(r'[^a-z0-9]+', '-', text)
    
    # Remove leading/trailing hyphens
    text = text.strip('-')
    
    # Replace multiple hyphens with single hyphen
    text = re.sub(r'-+', '-', text)
    
    return text


def safe_filename(name: str, max_length: int = 100) -> str:
    """
    Convert text to safe filename
    
    Args:
        name: Text to convert
        max_length: Maximum filename length
        
    Returns:
        Safe filename
    """
    # Replace invalid characters
    safe = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in name)
    safe = safe.strip().replace(' ', '_')
    
    # Limit length
    return safe[:max_length]


def extract_numbers(text: str) -> list[str]:
    """
    Extract all numbers from text
    
    Args:
        text: Text containing numbers
        
    Returns:
        List of number strings
    """
    return re.findall(r'[\d,]+\.?\d*', text)


def remove_multiple_spaces(text: str) -> str:
    """
    Remove multiple consecutive spaces
    
    Args:
        text: Text with potential multiple spaces
        
    Returns:
        Text with single spaces
    """
    return re.sub(r' +', ' ', text)
