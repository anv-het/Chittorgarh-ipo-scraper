"""
JSON Writer Module
Handles writing IPO data to JSON files
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

from config import get_config
from utils.logger import get_logger

logger = get_logger('json_writer')


class JSONWriter:
    """
    JSON file writer for IPO data
    """
    
    def __init__(self):
        self.config = get_config()
    
    def save(
        self, 
        data: List[Dict[str, Any]], 
        filename: str, 
        directory: Optional[Path] = None,
        include_timestamp: bool = False
    ) -> Optional[Path]:
        """
        Save data to JSON file
        
        Args:
            data: Data to save
            filename: Filename (without extension)
            directory: Directory to save in (defaults to data_raw_path)
            include_timestamp: Add timestamp to filename
            
        Returns:
            Path to saved file or None
        """
        if not self.config.save_to_json:
            logger.debug("JSON saving is disabled")
            return None
        
        # Determine save directory
        save_dir = directory or self.config.data_raw_path
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Build filename
        if include_timestamp:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            full_filename = f"{filename}_{timestamp}.json"
        else:
            full_filename = f"{filename}.json"
        
        filepath = save_dir / full_filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"Saved {len(data)} records to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to save JSON: {e}")
            return None
    
    def save_latest(self, data: List[Dict[str, Any]], filename: str) -> Optional[Path]:
        """
        Save data as 'latest' file (overwrites existing)
        
        Args:
            data: Data to save
            filename: Base filename
            
        Returns:
            Path to saved file
        """
        return self.save(data, f"{filename}_latest", include_timestamp=False)
    
    def save_timestamped(self, data: List[Dict[str, Any]], filename: str) -> Optional[Path]:
        """
        Save data with timestamp in filename
        
        Args:
            data: Data to save
            filename: Base filename
            
        Returns:
            Path to saved file
        """
        return self.save(data, filename, include_timestamp=True)
    
    def load(self, filepath: Path) -> List[Dict[str, Any]]:
        """
        Load data from JSON file
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Loaded data or empty list
        """
        if not filepath.exists():
            logger.warning(f"File not found: {filepath}")
            return []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load JSON: {e}")
            return []
    
    def load_latest(self, filename: str) -> List[Dict[str, Any]]:
        """
        Load the latest version of a file
        
        Args:
            filename: Base filename
            
        Returns:
            Loaded data
        """
        filepath = self.config.data_raw_path / f"{filename}_latest.json"
        return self.load(filepath)


# Global instance
_json_writer: Optional[JSONWriter] = None


def get_json_writer() -> JSONWriter:
    """Get JSON writer instance"""
    global _json_writer
    if _json_writer is None:
        _json_writer = JSONWriter()
    return _json_writer


def save_to_json(data: List[Dict], filename: str, timestamped: bool = False) -> Optional[Path]:
    """
    Convenience function to save data to JSON
    
    Args:
        data: Data to save
        filename: Base filename
        timestamped: Include timestamp in filename
        
    Returns:
        Path to saved file
    """
    writer = get_json_writer()
    
    if timestamped:
        return writer.save_timestamped(data, filename)
    else:
        return writer.save_latest(data, filename)


def load_from_json(filename: str) -> List[Dict]:
    """
    Convenience function to load data from JSON
    
    Args:
        filename: Base filename
        
    Returns:
        Loaded data
    """
    writer = get_json_writer()
    return writer.load_latest(filename)
