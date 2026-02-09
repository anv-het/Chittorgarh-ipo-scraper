"""
IPO List Fetcher Module
Fetches IPO list from Chittorgarh API
"""

import json
import html
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

from bs4 import BeautifulSoup

from config import get_config
from utils.logger import get_logger, log_header, log_progress
from utils.session_manager import get_session_manager
from utils.rate_limiter import get_rate_limiter, wait_for_logo

logger = get_logger('ipo_list_fetcher')


class IPOListFetcher:
    """
    Fetches IPO list from Chittorgarh API
    """
    
    def __init__(self):
        self.config = get_config()
        self.session_manager = get_session_manager()
        self.rate_limiter = get_rate_limiter()
    
    def _calculate_financial_year(self, date_obj: datetime) -> str:
        """
        Calculate Indian financial year (April-March)
        If date >= April: FY = YYYY-(YY+1)
        Else: FY = (YYYY-1)-YY
        """
        year = date_obj.year
        month = date_obj.month
        
        if month >= 4:  # April or later
            return f"{year}-{str(year + 1)[2:]}"
        else:  # Before April
            return f"{year - 1}-{str(year)[2:]}"
    
    def _build_api_url(self, date_obj: datetime) -> str:
        """
        Build dynamic API URL with current date and financial year
        """
        month = date_obj.month
        year = date_obj.year
        fy = self._calculate_financial_year(date_obj)
        
        base_url = self.config.api_base_url
        url = f"{base_url}/cloud/report/data-read/82/1/{month}/{year}/{fy}/0/all/0"
        
        # Add query params (v parameter seems to be a cache buster)
        url += f"?search=&v={datetime.now().strftime('%m-%d')}"
        
        return url
    
    def _clean_html(self, text: str) -> Dict[str, Optional[str]]:
        """
        Clean HTML from JSON field and extract text + href
        """
        if not text:
            return {"text": "", "href": None}
        
        # Decode escaped HTML like \u003C, \u003E
        text = html.unescape(text)
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(text, "lxml")
        
        return {
            "text": soup.get_text(strip=True),
            "href": soup.a["href"] if soup.a and soup.a.has_attr("href") else None
        }
    
    def _extract_ipo_id(self, company_url: Optional[str]) -> Optional[int]:
        """
        Extract IPO ID from company URL
        URL format: https://www.chittorgarh.com/ipo/company-name/1234/
        """
        if not company_url:
            return None
        
        try:
            parts = company_url.rstrip('/').split('/')
            if len(parts) >= 2:
                last_part = parts[-1]
                if last_part.isdigit():
                    return int(last_part)
        except:
            pass
        
        return None
    
    def fetch_ipo_list(self) -> List[Dict[str, Any]]:
        """
        Fetch IPO data from Chittorgarh API
        
        Returns:
            List of cleaned IPO records
        """
        today = datetime.now()
        url = self._build_api_url(today)
        
        log_header("Fetching IPO List from Chittorgarh API")
        logger.info(f"URL: {url}")
        logger.info(f"Date: {today.strftime('%d/%m/%Y')}")
        logger.info(f"Financial Year: {self._calculate_financial_year(today)}")
        
        # Add delay before request
        self.rate_limiter.wait()
        
        try:
            response = self.session_manager.get_json(url)
            logger.info("Successfully fetched IPO data")
            
            # Clean and normalize data
            cleaned_data = self._clean_ipo_data(response)
            logger.info(f"Cleaned {len(cleaned_data)} IPO records")
            
            return cleaned_data
            
        except Exception as e:
            logger.error(f"Failed to fetch IPO list: {e}")
            return []
    
    def _clean_ipo_data(self, json_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Clean and normalize IPO records from JSON response
        """
        cleaned_rows = []
        
        # Get data array from response
        data_rows = json_data.get("reportTableData", json_data.get("data", []))
        
        logger.info(f"Processing {len(data_rows)} IPO records...")
        
        for row in data_rows:
            # Clean HTML fields
            company = self._clean_html(row.get("Company", ""))
            lead_manager = self._clean_html(row.get("Left Lead Manager", ""))
            
            # Build clean record
            cleaned_row = {
                "company_name": company["text"],
                "company_url": company["href"],
                "ipo_id": self._extract_ipo_id(company["href"]),
                "api_open_date": row.get("Opening Date"),
                "api_close_date": row.get("Closing Date"),
                "api_listing_date": row.get("Listing Date"),
                "api_issue_price": row.get("Issue Price (Rs.)"),
                "api_issue_amount_cr": row.get("Total Issue Amount (Incl.Firm reservations) (Rs.cr.)"),
                "api_listing_at": row.get("Listing at"),
                "api_lead_manager": lead_manager["text"],
                "api_lead_manager_url": lead_manager["href"],
                "api_logo_url": row.get("~compare_image"),
                "api_scraped_at": datetime.now().isoformat()
            }
            
            cleaned_rows.append(cleaned_row)
        
        return cleaned_rows
    
    def download_logos(self, ipo_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Download logos for all IPO records
        
        Args:
            ipo_list: List of IPO records
            
        Returns:
            Updated IPO list with local logo paths
        """
        if not self.config.download_logos:
            logger.info("Logo download is disabled")
            return ipo_list
        
        log_header("Downloading IPO Logos")
        
        downloaded = 0
        total = len(ipo_list)
        
        for idx, record in enumerate(ipo_list, 1):
            logo_url = record.get("api_logo_url")
            company_name = record.get("company_name", f"company_{idx}")
            
            if not logo_url:
                continue
            
            # Generate filename
            safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in company_name)
            safe_name = safe_name.strip().replace(' ', '_')[:100]
            
            ext = Path(logo_url).suffix or '.png'
            filename = f"{safe_name}{ext}"
            
            save_path = self.config.logos_path / filename
            
            # Skip if exists
            if self.config.skip_existing_logos and save_path.exists():
                record["local_logo_local_path"] = str(save_path)
                continue
            
            # Download
            logger.debug(f"[{idx}/{total}] Downloading logo for {company_name}")
            
            if self.session_manager.download_file(logo_url, save_path, skip_existing=False):
                record["local_logo_local_path"] = str(save_path)
                downloaded += 1
            
            # Delay between downloads
            if idx < total:
                wait_for_logo()
        
        logger.info(f"Downloaded {downloaded}/{total} logos")
        return ipo_list
    
    def merge_with_existing(
        self, 
        new_data: List[Dict[str, Any]], 
        existing_data: List[Dict[str, Any]]
    ) -> tuple[List[Dict[str, Any]], int]:
        """
        Merge new IPO data with existing data, avoiding duplicates
        
        Args:
            new_data: New IPO records
            existing_data: Existing IPO records
            
        Returns:
            Tuple of (merged_data, new_records_count)
        """
        # Create set of existing IPO keys
        def get_ipo_key(record):
            return f"{record.get('company_name', '')}|{record.get('api_open_date', record.get('open_date', ''))}"
        
        existing_keys = {get_ipo_key(record) for record in existing_data}
        
        # Filter new data to only include IPOs not already in existing data
        new_records = []
        for record in new_data:
            key = get_ipo_key(record)
            if key not in existing_keys:
                new_records.append(record)
                existing_keys.add(key)
        
        # Combine existing and new data
        merged_data = existing_data + new_records
        
        # Sort by open date (newest first)
        merged_data.sort(key=lambda x: x.get("api_open_date", x.get("open_date", "")), reverse=True)
        
        return merged_data, len(new_records)


def fetch_ipo_list() -> List[Dict[str, Any]]:
    """Convenience function to fetch IPO list"""
    fetcher = IPOListFetcher()
    return fetcher.fetch_ipo_list()


def get_ipo_list_fetcher() -> IPOListFetcher:
    """Get IPO list fetcher instance"""
    return IPOListFetcher()


if __name__ == '__main__':
    # Test the fetcher
    fetcher = IPOListFetcher()
    ipo_list = fetcher.fetch_ipo_list()
    
    print(f"\nFetched {len(ipo_list)} IPOs")
    for ipo in ipo_list[:5]:
        print(f"  - {ipo['company_name']} (ID: {ipo['ipo_id']})")
