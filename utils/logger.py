"""
Logger Module
Provides centralized logging with rotation support
"""

import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime
from typing import Optional

from config import get_config


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colored output for console"""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        # Add color to level name
        if hasattr(sys.stdout, 'isatty') and sys.stdout.isatty():
            levelname = record.levelname
            if levelname in self.COLORS:
                record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"
        return super().format(record)


class ScraperLogger:
    """
    Centralized logger for the IPO scraper
    Supports file logging with rotation and colored console output
    """
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if ScraperLogger._logger is not None:
            return
        
        self.config = get_config()
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup the logger with handlers"""
        self.logger = logging.getLogger('ipo_scraper')
        self.logger.setLevel(getattr(logging, self.config.log_level.upper(), logging.INFO))
        
        # Clear existing handlers
        self.logger.handlers = []
        
        # Create formatters
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        console_formatter = ColoredFormatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%H:%M:%S'
        )
        
        # File handler with rotation
        if self.config.log_enabled and self.config.log_to_file:
            log_file = self.config.log_file_path
            log_file.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=self.config.log_max_size_mb * 1024 * 1024,
                backupCount=self.config.log_backup_count,
                encoding='utf-8'
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
        
        # Console handler
        if self.config.log_enabled and self.config.log_to_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
        
        ScraperLogger._logger = self.logger
    
    def get_logger(self) -> logging.Logger:
        """Get the logger instance"""
        return self.logger


# Module-level functions for convenience
_scraper_logger = None


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance
    
    Args:
        name: Optional logger name (for module-specific logging)
    
    Returns:
        Logger instance
    """
    global _scraper_logger
    
    if _scraper_logger is None:
        _scraper_logger = ScraperLogger()
    
    if name:
        return logging.getLogger(f'ipo_scraper.{name}')
    return _scraper_logger.get_logger()


def debug(msg: str, *args, **kwargs):
    """Log debug message"""
    get_logger().debug(msg, *args, **kwargs)


def info(msg: str, *args, **kwargs):
    """Log info message"""
    get_logger().info(msg, *args, **kwargs)


def warning(msg: str, *args, **kwargs):
    """Log warning message"""
    get_logger().warning(msg, *args, **kwargs)


def error(msg: str, *args, **kwargs):
    """Log error message"""
    get_logger().error(msg, *args, **kwargs)


def critical(msg: str, *args, **kwargs):
    """Log critical message"""
    get_logger().critical(msg, *args, **kwargs)


def exception(msg: str, *args, **kwargs):
    """Log exception with traceback"""
    get_logger().exception(msg, *args, **kwargs)


def log_separator(char: str = '=', length: int = 60):
    """Log a separator line"""
    info(char * length)


def log_header(title: str, char: str = '=', length: int = 60):
    """Log a header with title"""
    separator = char * length
    info(separator)
    info(f"  {title}")
    info(separator)


def log_scrape_start(ipo_name: str, url: str):
    """Log the start of scraping an IPO"""
    info(f"▶ Starting: {ipo_name}")
    debug(f"  URL: {url}")


def log_scrape_complete(ipo_name: str, success: bool = True):
    """Log completion of scraping an IPO"""
    if success:
        info(f"✓ Completed: {ipo_name}")
    else:
        warning(f"✗ Failed: {ipo_name}")


def log_progress(current: int, total: int, item_name: str = 'items'):
    """Log progress"""
    percentage = (current / total * 100) if total > 0 else 0
    info(f"Progress: {current}/{total} {item_name} ({percentage:.1f}%)")


if __name__ == '__main__':
    # Test logging
    logger = get_logger()
    
    log_header("IPO SCRAPER LOG TEST")
    debug("This is a debug message")
    info("This is an info message")
    warning("This is a warning message")
    error("This is an error message")
    critical("This is a critical message")
    
    log_scrape_start("Test IPO", "https://example.com/ipo")
    log_progress(5, 10, "IPOs")
    log_scrape_complete("Test IPO", True)
