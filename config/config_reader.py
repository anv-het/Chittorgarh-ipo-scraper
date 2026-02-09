"""
Configuration Reader Module
Reads environment variables from .env file and provides configuration settings
"""

import os
from pathlib import Path
from typing import Optional, Any
from dotenv import load_dotenv


class Config:
    """
    Configuration class that reads from .env file and provides
    type-safe access to all configuration settings
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        """Singleton pattern to ensure only one config instance"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize configuration by loading .env file"""
        if Config._initialized:
            return
            
        # Find project root (where .env file is located)
        self.project_root = self._find_project_root()
        
        # Load .env file
        env_path = self.project_root / '.env'
        if env_path.exists():
            load_dotenv(env_path)
        else:
            print(f"Warning: .env file not found at {env_path}")
            print("Using default configuration values")
        
        Config._initialized = True
    
    def _find_project_root(self) -> Path:
        """Find project root by looking for .env file"""
        current = Path(__file__).resolve().parent.parent
        
        # Check if .env exists in parent directories
        for _ in range(5):  # Max 5 levels up
            if (current / '.env').exists():
                return current
            current = current.parent
        
        # Default to script's grandparent directory
        return Path(__file__).resolve().parent.parent
    
    def _get_bool(self, key: str, default: bool = False) -> bool:
        """Get boolean value from environment"""
        value = os.getenv(key, str(default)).lower()
        return value in ('true', '1', 'yes', 'on')
    
    def _get_int(self, key: str, default: int = 0) -> int:
        """Get integer value from environment"""
        try:
            return int(os.getenv(key, str(default)))
        except ValueError:
            return default
    
    def _get_float(self, key: str, default: float = 0.0) -> float:
        """Get float value from environment"""
        try:
            return float(os.getenv(key, str(default)))
        except ValueError:
            return default
    
    def _get_str(self, key: str, default: str = '') -> str:
        """Get string value from environment"""
        return os.getenv(key, default)
    
    def _get_path(self, key: str, default: str = '') -> Path:
        """Get path value from environment (relative to project root)"""
        path_str = os.getenv(key, default)
        if path_str:
            return self.project_root / path_str
        return Path(default)
    
    # =========================================================================
    # MongoDB Configuration
    # =========================================================================
    
    @property
    def mongo_enabled(self) -> bool:
        return self._get_bool('MONGO_ENABLED', False)
    
    @property
    def mongo_uri(self) -> str:
        return self._get_str('MONGO_URI', 'mongodb://localhost:27017')
    
    @property
    def mongo_database(self) -> str:
        return self._get_str('MONGO_DATABASE', 'WEB_SCRAPING')
    
    @property
    def mongo_collection(self) -> str:
        return self._get_str('MONGO_COLLECTION', 'chittorgarh_ipo_data')
    
    # =========================================================================
    # SQL Server Configuration
    # =========================================================================
    
    @property
    def sql_enabled(self) -> bool:
        return self._get_bool('SQL_ENABLED', False)
    
    @property
    def sql_host(self) -> str:
        return self._get_str('SQL_HOST', 'localhost')
    
    @property
    def sql_port(self) -> int:
        return self._get_int('SQL_PORT', 1433)
    
    @property
    def sql_database(self) -> str:
        return self._get_str('SQL_DATABASE', 'WEB_SCRAPING')
    
    @property
    def sql_table(self) -> str:
        return self._get_str('SQL_TABLE', 'chittorgarh_ipo_data')
    
    @property
    def sql_user(self) -> str:
        return self._get_str('SQL_USER', 'sa')
    
    @property
    def sql_password(self) -> str:
        return self._get_str('SQL_PASSWORD', '')
    
    # =========================================================================
    # URL Configuration
    # =========================================================================
    
    @property
    def base_url(self) -> str:
        return self._get_str('BASE_URL', 'https://www.chittorgarh.com')
    
    @property
    def api_base_url(self) -> str:
        return self._get_str('API_BASE_URL', 'https://webnodejs.chittorgarh.com')
    
    @property
    def static_base_url(self) -> str:
        return self._get_str('STATIC_BASE_URL', 'https://www.chittorgarh.net')
    
    @property
    def subscription_url_pattern(self) -> str:
        return self._get_str(
            'SUBSCRIPTION_URL_PATTERN',
            'https://www.chittorgarh.net/documents/subscription/{ipo_id}/subscriptions.html'
        )
    
    # =========================================================================
    # Data Storage Switches
    # =========================================================================
    
    @property
    def save_to_json(self) -> bool:
        return self._get_bool('SAVE_TO_JSON', True)
    
    @property
    def save_to_mongo(self) -> bool:
        return self._get_bool('SAVE_TO_MONGO', False)
    
    @property
    def save_to_sql(self) -> bool:
        return self._get_bool('SAVE_TO_SQL', False)
    
    @property
    def save_raw_html(self) -> bool:
        return self._get_bool('SAVE_RAW_HTML', False)
    
    @property
    def save_debug_html(self) -> bool:
        return self._get_bool('SAVE_DEBUG_HTML', True)
    
    # =========================================================================
    # Logo Download Settings
    # =========================================================================
    
    @property
    def download_logos(self) -> bool:
        return self._get_bool('DOWNLOAD_LOGOS', True)
    
    @property
    def skip_existing_logos(self) -> bool:
        return self._get_bool('SKIP_EXISTING_LOGOS', True)
    
    @property
    def logo_download_delay_min(self) -> float:
        return self._get_float('LOGO_DOWNLOAD_DELAY_MIN', 0.5)
    
    @property
    def logo_download_delay_max(self) -> float:
        return self._get_float('LOGO_DOWNLOAD_DELAY_MAX', 1.5)
    
    # =========================================================================
    # Scraping Delay Settings
    # =========================================================================
    
    @property
    def delay_min(self) -> float:
        return self._get_float('DELAY_MIN', 2.5)
    
    @property
    def delay_max(self) -> float:
        return self._get_float('DELAY_MAX', 5.5)
    
    @property
    def long_delay_min(self) -> float:
        return self._get_float('LONG_DELAY_MIN', 10.0)
    
    @property
    def long_delay_max(self) -> float:
        return self._get_float('LONG_DELAY_MAX', 15.0)
    
    @property
    def long_delay_after_count(self) -> int:
        return self._get_int('LONG_DELAY_AFTER_COUNT', 10)
    
    @property
    def request_timeout(self) -> int:
        return self._get_int('REQUEST_TIMEOUT', 30)
    
    # =========================================================================
    # Cron Job Settings
    # =========================================================================
    
    @property
    def cron_enabled(self) -> bool:
        return self._get_bool('CRON_ENABLED', False)
    
    @property
    def cron_schedule(self) -> str:
        return self._get_str('CRON_SCHEDULE', '0 9 * * *')
    
    @property
    def cron_run_between_start(self) -> str:
        return self._get_str('CRON_RUN_BETWEEN_START', '09:00')
    
    @property
    def cron_run_between_end(self) -> str:
        return self._get_str('CRON_RUN_BETWEEN_END', '18:00')
    
    # =========================================================================
    # Logging Configuration
    # =========================================================================
    
    @property
    def log_enabled(self) -> bool:
        return self._get_bool('LOG_ENABLED', True)
    
    @property
    def log_level(self) -> str:
        return self._get_str('LOG_LEVEL', 'INFO')
    
    @property
    def log_to_file(self) -> bool:
        return self._get_bool('LOG_TO_FILE', True)
    
    @property
    def log_to_console(self) -> bool:
        return self._get_bool('LOG_TO_CONSOLE', True)
    
    @property
    def log_file_path(self) -> Path:
        return self._get_path('LOG_FILE_PATH', 'data/logs/scraper.log')
    
    @property
    def log_max_size_mb(self) -> int:
        return self._get_int('LOG_MAX_SIZE_MB', 10)
    
    @property
    def log_backup_count(self) -> int:
        return self._get_int('LOG_BACKUP_COUNT', 5)
    
    # =========================================================================
    # File Paths
    # =========================================================================
    
    @property
    def data_raw_path(self) -> Path:
        return self._get_path('DATA_RAW_PATH', 'data/raw')
    
    @property
    def data_cleaned_path(self) -> Path:
        return self._get_path('DATA_CLEANED_PATH', 'data/cleaned')
    
    @property
    def data_formatted_path(self) -> Path:
        return self._get_path('DATA_FORMATTED_PATH', 'data/formatted')
    
    @property
    def logos_path(self) -> Path:
        return self._get_path('LOGOS_PATH', 'logos')
    
    @property
    def session_file_path(self) -> Path:
        return self._get_path('SESSION_FILE_PATH', 'data/session.pkl')
    
    # =========================================================================
    # Output File Names
    # =========================================================================
    
    @property
    def ipo_list_file(self) -> str:
        return self._get_str('IPO_LIST_FILE', 'ipo_data_list.json')
    
    @property
    def ipo_details_raw_file(self) -> str:
        return self._get_str('IPO_DETAILS_RAW_FILE', 'all_ipo_details_raw.json')
    
    @property
    def ipo_details_cleaned_file(self) -> str:
        return self._get_str('IPO_DETAILS_CLEANED_FILE', 'ipo_details_cleaned.json')
    
    @property
    def ipo_details_formatted_file(self) -> str:
        return self._get_str('IPO_DETAILS_FORMATTED_FILE', 'ipo_details_formatted.json')
    
    @property
    def subscription_data_file(self) -> str:
        return self._get_str('SUBSCRIPTION_DATA_FILE', 'ipo_subscription_data.json')
    
    # =========================================================================
    # Scraper Behavior
    # =========================================================================
    
    @property
    def max_retries(self) -> int:
        return self._get_int('MAX_RETRIES', 3)
    
    @property
    def retry_delay(self) -> int:
        return self._get_int('RETRY_DELAY', 5)
    
    @property
    def skip_already_scraped(self) -> bool:
        return self._get_bool('SKIP_ALREADY_SCRAPED', True)
    
    @property
    def incremental_update(self) -> bool:
        return self._get_bool('INCREMENTAL_UPDATE', True)
    
    # =========================================================================
    # User Agent
    # =========================================================================
    
    @property
    def user_agent(self) -> str:
        return self._get_str(
            'USER_AGENT',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36'
        )
    
    # =========================================================================
    # Helper Methods
    # =========================================================================
    
    def get_full_path(self, relative_path: str) -> Path:
        """Get full path from relative path"""
        return self.project_root / relative_path
    
    def ensure_directories(self):
        """Create all required directories if they don't exist"""
        directories = [
            self.data_raw_path,
            self.data_cleaned_path,
            self.data_formatted_path,
            self.logos_path,
            self.log_file_path.parent,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def to_dict(self) -> dict:
        """Export all configuration as dictionary"""
        return {
            # MongoDB
            'mongo_enabled': self.mongo_enabled,
            'mongo_uri': self.mongo_uri,
            'mongo_database': self.mongo_database,
            'mongo_collection': self.mongo_collection,
            # SQL
            'sql_enabled': self.sql_enabled,
            'sql_host': self.sql_host,
            'sql_port': self.sql_port,
            'sql_database': self.sql_database,
            # URLs
            'base_url': self.base_url,
            'api_base_url': self.api_base_url,
            'static_base_url': self.static_base_url,
            # Storage switches
            'save_to_json': self.save_to_json,
            'save_to_mongo': self.save_to_mongo,
            'save_to_sql': self.save_to_sql,
            # Delays
            'delay_min': self.delay_min,
            'delay_max': self.delay_max,
            # Paths
            'project_root': str(self.project_root),
            'data_raw_path': str(self.data_raw_path),
            'logos_path': str(self.logos_path),
        }
    
    def print_config(self):
        """Print current configuration (for debugging)"""
        print("\n" + "=" * 60)
        print("CURRENT CONFIGURATION")
        print("=" * 60)
        for key, value in self.to_dict().items():
            print(f"  {key}: {value}")
        print("=" * 60 + "\n")


# Create global config instance
config = Config()


def get_config() -> Config:
    """Get the global configuration instance"""
    return config


if __name__ == '__main__':
    # Test configuration loading
    cfg = get_config()
    cfg.print_config()
