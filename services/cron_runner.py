"""
Cron Runner Module
Scheduled execution of the IPO scraper
"""

import time
import signal
import sys
from datetime import datetime, timedelta
from typing import Callable, Optional
import threading

from config import get_config
from utils.logger import get_logger, log_header

logger = get_logger('cron_runner')


class CronRunner:
    """
    Cron-like scheduler for running the scraper at specified intervals
    """
    
    def __init__(self, job_function: Callable):
        """
        Initialize cron runner
        
        Args:
            job_function: Function to run on schedule
        """
        self.config = get_config()
        self.job_function = job_function
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
    
    def _parse_cron_schedule(self, cron_expression: str) -> dict:
        """
        Parse simple cron expression (minute hour day month weekday)
        Supports: *, specific values, */n intervals
        
        Args:
            cron_expression: Cron expression string
            
        Returns:
            Dictionary with parsed values
        """
        parts = cron_expression.split()
        if len(parts) != 5:
            raise ValueError(f"Invalid cron expression: {cron_expression}")
        
        return {
            'minute': parts[0],
            'hour': parts[1],
            'day': parts[2],
            'month': parts[3],
            'weekday': parts[4]
        }
    
    def _matches_cron(self, schedule: dict, dt: datetime) -> bool:
        """
        Check if datetime matches cron schedule
        
        Args:
            schedule: Parsed cron schedule
            dt: Datetime to check
            
        Returns:
            True if matches
        """
        def matches_field(field_value: str, dt_value: int) -> bool:
            if field_value == '*':
                return True
            
            if field_value.startswith('*/'):
                interval = int(field_value[2:])
                return dt_value % interval == 0
            
            if ',' in field_value:
                values = [int(v) for v in field_value.split(',')]
                return dt_value in values
            
            return int(field_value) == dt_value
        
        return (
            matches_field(schedule['minute'], dt.minute) and
            matches_field(schedule['hour'], dt.hour) and
            matches_field(schedule['day'], dt.day) and
            matches_field(schedule['month'], dt.month) and
            matches_field(schedule['weekday'], dt.weekday())
        )
    
    def _is_within_run_hours(self) -> bool:
        """Check if current time is within allowed run hours"""
        try:
            start = datetime.strptime(self.config.cron_run_between_start, '%H:%M').time()
            end = datetime.strptime(self.config.cron_run_between_end, '%H:%M').time()
            now = datetime.now().time()
            
            if start <= end:
                return start <= now <= end
            else:
                # Overnight range
                return now >= start or now <= end
                
        except ValueError:
            return True
    
    def _run_job(self):
        """Run the scheduled job"""
        log_header("SCHEDULED JOB STARTING")
        logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            self.job_function()
            logger.info("Job completed successfully")
        except Exception as e:
            logger.error(f"Job failed: {e}")
    
    def _schedule_loop(self):
        """Main scheduling loop"""
        logger.info("Cron scheduler started")
        logger.info(f"Schedule: {self.config.cron_schedule}")
        logger.info(f"Run between: {self.config.cron_run_between_start} - {self.config.cron_run_between_end}")
        
        schedule = self._parse_cron_schedule(self.config.cron_schedule)
        last_run_minute = -1
        
        while not self._stop_event.is_set():
            now = datetime.now()
            
            # Check if we should run (matching cron and within hours)
            if (
                self._matches_cron(schedule, now) and
                self._is_within_run_hours() and
                now.minute != last_run_minute
            ):
                last_run_minute = now.minute
                self._run_job()
            
            # Sleep for a minute before checking again
            self._stop_event.wait(60)
        
        logger.info("Cron scheduler stopped")
    
    def start(self):
        """Start the cron scheduler"""
        if not self.config.cron_enabled:
            logger.warning("Cron is disabled in configuration")
            return
        
        if self._thread and self._thread.is_alive():
            logger.warning("Cron scheduler already running")
            return
        
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._schedule_loop, daemon=True)
        self._thread.start()
        
        logger.info("Cron scheduler started in background")
    
    def stop(self):
        """Stop the cron scheduler"""
        self._stop_event.set()
        
        if self._thread:
            self._thread.join(timeout=5)
            self._thread = None
        
        logger.info("Cron scheduler stopped")
    
    def run_once(self):
        """Run the job once immediately"""
        self._run_job()
    
    def run_blocking(self):
        """Run scheduler in blocking mode (foreground)"""
        if not self.config.cron_enabled:
            logger.warning("Cron is disabled in configuration")
            return
        
        # Setup signal handlers
        def signal_handler(signum, frame):
            logger.info("Received shutdown signal")
            self.stop()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        log_header("CRON SCHEDULER - RUNNING")
        self._schedule_loop()


def run_cron(job_function: Callable, blocking: bool = True):
    """
    Convenience function to run cron scheduler
    
    Args:
        job_function: Function to schedule
        blocking: Run in blocking mode
    """
    runner = CronRunner(job_function)
    
    if blocking:
        runner.run_blocking()
    else:
        runner.start()
        return runner


if __name__ == '__main__':
    # Test cron runner
    def test_job():
        print(f"Test job running at {datetime.now()}")
    
    # Run once
    runner = CronRunner(test_job)
    runner.run_once()
