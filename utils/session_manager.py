"""
Session Manager Module
Manages HTTP sessions and session persistence with pickle
"""

import os
import pickle
import time
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import get_config
from utils.logger import get_logger

logger = get_logger('session_manager')


class SessionManager:
    """
    Manages HTTP sessions with:
    - Session persistence (pickle)
    - Automatic retry logic
    - Request headers management
    - Cookie management
    """
    
    def __init__(self, session_file: Optional[Path] = None):
        """
        Initialize session manager
        
        Args:
            session_file: Path to session pickle file
        """
        self.config = get_config()
        self.session_file = session_file or self.config.session_file_path
        self.session: Optional[requests.Session] = None
        self._last_request_time: float = 0
        
    def _create_new_session(self) -> requests.Session:
        """Create a new session with retry logic"""
        session = requests.Session()
        
        # Setup retry strategy
        retry_strategy = Retry(
            total=self.config.max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "POST", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        
        # Set default headers
        session.headers.update({
            'User-Agent': self.config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        return session
    
    def get_session(self) -> requests.Session:
        """
        Get or create HTTP session
        Loads from pickle if exists, creates new otherwise
        
        Returns:
            requests.Session instance
        """
        if self.session is not None:
            return self.session
        
        # Try to load existing session
        if self.session_file.exists():
            try:
                with open(self.session_file, 'rb') as f:
                    self.session = pickle.load(f)
                logger.info(f"Loaded existing session from {self.session_file}")
                
                # Update user agent in case it changed
                self.session.headers['User-Agent'] = self.config.user_agent
                return self.session
                
            except Exception as e:
                logger.warning(f"Failed to load session: {e}. Creating new session.")
        
        # Create new session
        self.session = self._create_new_session()
        logger.info("Created new HTTP session")
        return self.session
    
    def save_session(self):
        """Save current session to pickle file"""
        if self.session is None:
            return
            
        try:
            self.session_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.session_file, 'wb') as f:
                pickle.dump(self.session, f)
            logger.debug(f"Session saved to {self.session_file}")
        except Exception as e:
            logger.error(f"Failed to save session: {e}")
    
    def clear_session(self):
        """Clear current session and delete pickle file"""
        self.session = None
        if self.session_file.exists():
            self.session_file.unlink()
            logger.info("Session cleared and file deleted")
    
    def get(self, url: str, **kwargs) -> requests.Response:
        """
        Make GET request with session
        
        Args:
            url: URL to request
            **kwargs: Additional arguments for requests.get
            
        Returns:
            Response object
        """
        session = self.get_session()
        
        # Set timeout if not provided
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.config.request_timeout
        
        logger.debug(f"GET: {url}")
        response = session.get(url, **kwargs)
        self._last_request_time = time.time()
        
        return response
    
    def post(self, url: str, **kwargs) -> requests.Response:
        """
        Make POST request with session
        
        Args:
            url: URL to request
            **kwargs: Additional arguments for requests.post
            
        Returns:
            Response object
        """
        session = self.get_session()
        
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.config.request_timeout
        
        logger.debug(f"POST: {url}")
        response = session.post(url, **kwargs)
        self._last_request_time = time.time()
        
        return response
    
    def get_json(self, url: str, **kwargs) -> Dict[str, Any]:
        """
        Make GET request and return JSON
        
        Args:
            url: URL to request
            **kwargs: Additional arguments for requests.get
            
        Returns:
            Parsed JSON response
        """
        response = self.get(url, **kwargs)
        response.raise_for_status()
        return response.json()
    
    def get_text(self, url: str, **kwargs) -> str:
        """
        Make GET request and return text
        
        Args:
            url: URL to request
            **kwargs: Additional arguments for requests.get
            
        Returns:
            Response text
        """
        response = self.get(url, **kwargs)
        response.raise_for_status()
        return response.text
    
    def download_file(self, url: str, save_path: Path, skip_existing: bool = True) -> bool:
        """
        Download file from URL
        
        Args:
            url: URL to download
            save_path: Path to save file
            skip_existing: Skip if file already exists
            
        Returns:
            True if downloaded, False if skipped or failed
        """
        if skip_existing and save_path.exists():
            logger.debug(f"Skipping existing file: {save_path}")
            return False
        
        try:
            response = self.get(url, stream=True)
            response.raise_for_status()
            
            save_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.debug(f"Downloaded: {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to download {url}: {e}")
            return False
    
    def set_cookies(self, cookies: Dict[str, str]):
        """Set cookies on the session"""
        session = self.get_session()
        session.cookies.update(cookies)
        logger.debug(f"Updated cookies: {list(cookies.keys())}")
    
    def get_cookies(self) -> Dict[str, str]:
        """Get current session cookies"""
        session = self.get_session()
        return dict(session.cookies)
    
    @property
    def time_since_last_request(self) -> float:
        """Get seconds since last request"""
        if self._last_request_time == 0:
            return float('inf')
        return time.time() - self._last_request_time


# Global session manager instance
_session_manager: Optional[SessionManager] = None


def get_session_manager() -> SessionManager:
    """Get the global session manager instance"""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager


def get_session() -> requests.Session:
    """Get the HTTP session"""
    return get_session_manager().get_session()


def save_session():
    """Save the current session"""
    get_session_manager().save_session()


if __name__ == '__main__':
    # Test session manager
    manager = get_session_manager()
    
    # Test GET request
    response = manager.get("https://httpbin.org/get")
    print(f"Status: {response.status_code}")
    
    # Save session
    manager.save_session()
    print("Session saved!")
