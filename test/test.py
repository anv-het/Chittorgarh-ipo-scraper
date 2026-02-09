"""
Basic tests for the Chittorgarh IPO Scraper

Run with: pytest test/test.py -v
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestConfig:
    """Test configuration module"""
    
    def test_config_singleton(self):
        """Test that Config is a singleton"""
        from config import get_config
        
        config1 = get_config()
        config2 = get_config()
        
        assert config1 is config2
    
    def test_config_properties(self):
        """Test that config has required properties"""
        from config import get_config
        
        config = get_config()
        
        # Check URL properties
        assert hasattr(config, 'base_url')
        assert hasattr(config, 'api_base_url')
        
        # Check path properties
        assert hasattr(config, 'data_raw_path')
        assert hasattr(config, 'logos_path')
        
        # Check toggle properties
        assert hasattr(config, 'save_to_json')
        assert hasattr(config, 'save_to_mongo')


class TestCleaners:
    """Test data cleaning modules"""
    
    def test_clean_text(self):
        """Test text cleaning"""
        from cleaners import clean_text
        
        assert clean_text("  Hello  World  ") == "Hello World"
        assert clean_text("\n\t Tab newline \n") == "Tab newline"
        assert clean_text(None) == ""
    
    def test_clean_html_text(self):
        """Test HTML text cleaning"""
        from cleaners import clean_html_text
        
        assert clean_html_text("<p>Hello</p>") == "Hello"
        assert clean_html_text("<b>Bold</b> text") == "Bold text"
    
    def test_parse_number(self):
        """Test number parsing"""
        from cleaners import parse_number
        
        assert parse_number("1,234.56") == 1234.56
        assert parse_number("₹500") == 500.0
        assert parse_number("invalid") is None
    
    def test_parse_date(self):
        """Test date parsing"""
        from cleaners import parse_date
        
        result = parse_date("Jan 15, 2024")
        assert result is not None
        
        result = parse_date("15-01-2024")
        assert result is not None


class TestURLUtils:
    """Test URL utility functions"""
    
    def test_build_full_url(self):
        """Test URL building"""
        from utils.url_utils import build_full_url
        
        result = build_full_url("/ipo/test-ipo")
        assert result.endswith("/ipo/test-ipo")
    
    def test_extract_ipo_id(self):
        """Test IPO ID extraction"""
        from utils.url_utils import extract_ipo_id
        
        result = extract_ipo_id("/ipo/test-company-ipo/")
        assert result == "test-company-ipo"
        
        result = extract_ipo_id("/ipo/another-ipo/details/")
        assert result == "another-ipo"


class TestAmountParser:
    """Test amount parsing"""
    
    def test_parse_amount_crore(self):
        """Test crore amount parsing"""
        from cleaners import parse_amount_crore
        
        assert parse_amount_crore("₹100 crore") == 100.0
        assert parse_amount_crore("Rs. 50 cr") == 50.0
        assert parse_amount_crore("invalid") is None
    
    def test_parse_price_band(self):
        """Test price band parsing"""
        from cleaners import parse_price_band
        
        result = parse_price_band("₹100 to ₹105")
        assert result['min_price'] == 100.0
        assert result['max_price'] == 105.0
        
        result = parse_price_band("₹500")
        assert result['min_price'] == 500.0


class TestLogger:
    """Test logging module"""
    
    def test_get_logger(self):
        """Test logger creation"""
        from utils.logger import get_logger
        
        logger = get_logger('test')
        assert logger is not None
        assert logger.name == 'test'
    
    def test_multiple_loggers(self):
        """Test that same name returns same logger"""
        from utils.logger import get_logger
        
        logger1 = get_logger('same_name')
        logger2 = get_logger('same_name')
        
        # Should be the same logger
        assert logger1.name == logger2.name


class TestRateLimiter:
    """Test rate limiter"""
    
    def test_rate_limiter_singleton(self):
        """Test that RateLimiter is a singleton"""
        from utils.rate_limiter import get_rate_limiter
        
        limiter1 = get_rate_limiter()
        limiter2 = get_rate_limiter()
        
        assert limiter1 is limiter2


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
