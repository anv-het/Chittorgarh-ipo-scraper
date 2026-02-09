"""
Rate Limiter Module
Controls request rate to avoid overwhelming target servers
"""

import time
import random
from typing import Optional
from datetime import datetime

from config import get_config
from utils.logger import get_logger

logger = get_logger('rate_limiter')


class RateLimiter:
    """
    Rate limiter for controlling request frequency
    
    Features:
    - Random delay between requests
    - Long delays after N requests
    - Time-based restrictions (only run during certain hours)
    """
    
    def __init__(self):
        self.config = get_config()
        self.request_count = 0
        self._last_request_time: float = 0
    
    def wait(self, force_long_delay: bool = False):
        """
        Wait before next request
        
        Args:
            force_long_delay: Force a long delay regardless of count
        """
        self.request_count += 1
        
        # Determine delay type
        use_long_delay = force_long_delay or (
            self.config.long_delay_after_count > 0 and
            self.request_count % self.config.long_delay_after_count == 0
        )
        
        if use_long_delay:
            delay = random.uniform(
                self.config.long_delay_min,
                self.config.long_delay_max
            )
            logger.info(f"Long delay: {delay:.1f}s (after {self.request_count} requests)")
        else:
            delay = random.uniform(
                self.config.delay_min,
                self.config.delay_max
            )
            logger.debug(f"Delay: {delay:.1f}s")
        
        time.sleep(delay)
        self._last_request_time = time.time()
    
    def wait_for_logo(self):
        """Wait before downloading a logo (shorter delay)"""
        delay = random.uniform(
            self.config.logo_download_delay_min,
            self.config.logo_download_delay_max
        )
        logger.debug(f"Logo delay: {delay:.1f}s")
        time.sleep(delay)
    
    def wait_retry(self, attempt: int = 1):
        """
        Wait before retry with exponential backoff
        
        Args:
            attempt: Current retry attempt number (1-based)
        """
        delay = self.config.retry_delay * (2 ** (attempt - 1))
        delay = min(delay, 60)  # Cap at 60 seconds
        logger.info(f"Retry delay (attempt {attempt}): {delay}s")
        time.sleep(delay)
    
    def is_within_allowed_hours(self) -> bool:
        """
        Check if current time is within allowed running hours
        
        Returns:
            True if within allowed hours or no restriction set
        """
        if not self.config.cron_enabled:
            return True
        
        try:
            start_time = datetime.strptime(self.config.cron_run_between_start, '%H:%M').time()
            end_time = datetime.strptime(self.config.cron_run_between_end, '%H:%M').time()
            current_time = datetime.now().time()
            
            if start_time <= end_time:
                return start_time <= current_time <= end_time
            else:
                # Handle overnight range (e.g., 22:00 to 06:00)
                return current_time >= start_time or current_time <= end_time
                
        except ValueError as e:
            logger.warning(f"Invalid time format in config: {e}")
            return True
    
    def wait_until_allowed(self):
        """Wait until we're within allowed running hours"""
        while not self.is_within_allowed_hours():
            logger.info(f"Outside allowed hours ({self.config.cron_run_between_start} - {self.config.cron_run_between_end})")
            logger.info("Waiting 5 minutes...")
            time.sleep(300)  # Wait 5 minutes
    
    def reset_count(self):
        """Reset request count"""
        self.request_count = 0
        logger.debug("Request count reset")
    
    @property
    def total_requests(self) -> int:
        """Get total request count"""
        return self.request_count
    
    @property
    def time_since_last_request(self) -> float:
        """Get seconds since last request"""
        if self._last_request_time == 0:
            return float('inf')
        return time.time() - self._last_request_time


# Global rate limiter instance
_rate_limiter: Optional[RateLimiter] = None


def get_rate_limiter() -> RateLimiter:
    """Get the global rate limiter instance"""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter


def wait():
    """Wait before next request"""
    get_rate_limiter().wait()


def wait_long():
    """Force a long delay"""
    get_rate_limiter().wait(force_long_delay=True)


def wait_for_logo():
    """Wait before downloading logo"""
    get_rate_limiter().wait_for_logo()


def wait_retry(attempt: int = 1):
    """Wait before retry"""
    get_rate_limiter().wait_retry(attempt)


if __name__ == '__main__':
    # Test rate limiter
    limiter = get_rate_limiter()
    
    print("Testing rate limiter...")
    print(f"Within allowed hours: {limiter.is_within_allowed_hours()}")
    
    # Test delays
    for i in range(3):
        print(f"\nRequest {i+1}")
        limiter.wait()
        print(f"Time since last: {limiter.time_since_last_request:.1f}s")
    
    print(f"\nTotal requests: {limiter.total_requests}")
