"""
URL Utilities Module
Helper functions for URL manipulation and construction
"""

import re
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse
from typing import Optional, Dict, List, Tuple

from config import get_config


def make_absolute_url(url: str, base_url: Optional[str] = None) -> str:
    """
    Convert relative URL to absolute URL
    
    Args:
        url: URL (relative or absolute)
        base_url: Base URL to use (defaults to config base_url)
    
    Returns:
        Absolute URL
    """
    if not url:
        return ''
    
    # Already absolute
    if url.startswith(('http://', 'https://')):
        return url
    
    config = get_config()
    base = base_url or config.base_url
    
    return urljoin(base, url)


def get_ipo_detail_url(ipo_path: str) -> str:
    """
    Get full URL for IPO detail page
    
    Args:
        ipo_path: Relative path like '/report/ipo-detail/123/some-ipo'
    
    Returns:
        Full URL
    """
    config = get_config()
    return urljoin(config.base_url, ipo_path)


def get_subscription_url(ipo_id: str) -> str:
    """
    Get subscription data URL for an IPO
    
    Args:
        ipo_id: IPO ID number
    
    Returns:
        Subscription page URL
    """
    config = get_config()
    return config.subscription_url_pattern.format(ipo_id=ipo_id)


def get_api_url(endpoint: str) -> str:
    """
    Get full API URL
    
    Args:
        endpoint: API endpoint path
    
    Returns:
        Full API URL
    """
    config = get_config()
    return urljoin(config.api_base_url, endpoint)


def get_static_url(path: str) -> str:
    """
    Get full static content URL
    
    Args:
        path: Static content path
    
    Returns:
        Full static URL
    """
    config = get_config()
    return urljoin(config.static_base_url, path)


def extract_ipo_id(url: str) -> Optional[str]:
    """
    Extract IPO ID from URL
    
    Args:
        url: IPO detail URL
    
    Returns:
        IPO ID or None
    
    Examples:
        /report/ipo-detail/123/some-ipo -> '123'
        https://www.chittorgarh.com/report/ipo-detail/456/other -> '456'
    """
    # Pattern: /ipo-detail/ID/ or /ipo-detail/ID
    match = re.search(r'/ipo-detail/(\d+)', url)
    if match:
        return match.group(1)
    return None


def extract_company_slug(url: str) -> Optional[str]:
    """
    Extract company slug from URL
    
    Args:
        url: IPO detail URL
    
    Returns:
        Company slug or None
    
    Examples:
        /report/ipo-detail/123/some-company-ipo -> 'some-company-ipo'
    """
    # Pattern: /ipo-detail/ID/SLUG
    match = re.search(r'/ipo-detail/\d+/([^/?]+)', url)
    if match:
        return match.group(1)
    return None


def clean_url(url: str) -> str:
    """
    Clean and normalize URL
    
    Args:
        url: URL to clean
    
    Returns:
        Cleaned URL
    """
    if not url:
        return ''
    
    url = url.strip()
    
    # Remove trailing slashes
    url = url.rstrip('/')
    
    # Remove fragments
    parsed = urlparse(url)
    clean = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        parsed.query,
        ''  # Remove fragment
    ))
    
    return clean


def add_query_params(url: str, params: Dict[str, str]) -> str:
    """
    Add query parameters to URL
    
    Args:
        url: Base URL
        params: Parameters to add
    
    Returns:
        URL with parameters
    """
    parsed = urlparse(url)
    existing_params = parse_qs(parsed.query)
    
    # Update with new params (overwrite existing)
    for key, value in params.items():
        existing_params[key] = [value]
    
    new_query = urlencode(existing_params, doseq=True)
    
    return urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        new_query,
        parsed.fragment
    ))


def get_domain(url: str) -> str:
    """
    Extract domain from URL
    
    Args:
        url: Full URL
    
    Returns:
        Domain name
    """
    parsed = urlparse(url)
    return parsed.netloc


def is_valid_url(url: str) -> bool:
    """
    Check if URL is valid
    
    Args:
        url: URL to check
    
    Returns:
        True if valid URL
    """
    if not url:
        return False
    
    try:
        parsed = urlparse(url)
        return bool(parsed.scheme and parsed.netloc)
    except:
        return False


def get_logo_url(logo_path: str) -> str:
    """
    Get full URL for company logo
    
    Args:
        logo_path: Relative logo path
    
    Returns:
        Full logo URL
    """
    if not logo_path:
        return ''
    
    # Already absolute
    if logo_path.startswith(('http://', 'https://')):
        return logo_path
    
    config = get_config()
    
    # Try static URL first (common for images)
    if logo_path.startswith('/'):
        return urljoin(config.static_base_url, logo_path)
    
    return urljoin(config.base_url, logo_path)


def get_logo_filename(logo_url: str, ipo_id: str, company_name: str) -> str:
    """
    Generate logo filename from URL
    
    Args:
        logo_url: Logo URL
        ipo_id: IPO ID
        company_name: Company name
    
    Returns:
        Filename for logo
    """
    # Get extension from URL
    parsed = urlparse(logo_url)
    path = parsed.path
    
    ext = '.png'  # Default
    if '.' in path:
        ext = '.' + path.rsplit('.', 1)[-1].lower()
        if ext not in ['.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg']:
            ext = '.png'
    
    # Clean company name for filename
    clean_name = re.sub(r'[^\w\s-]', '', company_name)
    clean_name = re.sub(r'\s+', '_', clean_name)
    clean_name = clean_name[:50]  # Limit length
    
    return f"{ipo_id}_{clean_name}{ext}"


if __name__ == '__main__':
    # Test URL utilities
    print("Testing URL utilities...")
    
    # Test make_absolute_url
    print(f"\nmake_absolute_url('/test'): {make_absolute_url('/test')}")
    
    # Test extract_ipo_id
    test_url = '/report/ipo-detail/123/test-company-ipo'
    print(f"\nextract_ipo_id('{test_url}'): {extract_ipo_id(test_url)}")
    print(f"extract_company_slug('{test_url}'): {extract_company_slug(test_url)}")
    
    # Test get_subscription_url
    print(f"\nget_subscription_url('123'): {get_subscription_url('123')}")
    
    # Test clean_url
    print(f"\nclean_url(' https://test.com/path/ '): {clean_url(' https://test.com/path/ ')}")
