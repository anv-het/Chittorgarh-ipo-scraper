"""
Subscription Scraper Module
Scrapes live subscription data from Chittorgarh subscription pages
"""

import re
from datetime import datetime
from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup, Tag

from config import get_config
from utils.logger import get_logger
from utils.session_manager import get_session_manager
from utils.rate_limiter import get_rate_limiter
from utils.url_utils import get_subscription_url

logger = get_logger('subscription_scraper')


def clean_text(text: Optional[str]) -> str:
    """Clean text by removing extra whitespace"""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text).strip()


def parse_number(text: Optional[str]) -> Optional[int | float]:
    """Parse numbers from text, handling commas and dashes"""
    if not text or text.strip() in ['-', '']:
        return None
    cleaned = text.strip().replace(',', '')
    try:
        if '.' in cleaned:
            return float(cleaned)
        else:
            return int(cleaned)
    except ValueError:
        return None


class SubscriptionScraper:
    """
    Scraper for live IPO subscription data
    """
    
    def __init__(self):
        self.config = get_config()
        self.session_manager = get_session_manager()
        self.rate_limiter = get_rate_limiter()
    
    def _parse_subscription_text(self, text: str) -> Dict[str, Any]:
        """
        Parse subscription summary text to extract overall subscription and timestamp
        """
        result = {
            'subscription_text': clean_text(text),
            'overall_subscription': None,
            'timestamp': None,
            'day': None
        }
        
        # Extract overall subscription (first number with "times")
        overall_match = re.search(r'subscribed\s+([\d.]+)\s+times', text)
        if overall_match:
            result['overall_subscription'] = float(overall_match.group(1))
        
        # Extract timestamp - matches patterns like "February 4, 2026 1:59:23 PM"
        timestamp_match = re.search(r'([A-Za-z]+\s+\d+,\s+\d{4}\s+\d+:\d+:\d+\s+[AP]M)', text)
        if timestamp_match:
            try:
                dt = datetime.strptime(timestamp_match.group(1), '%B %d, %Y %I:%M:%S %p')
                result['timestamp'] = dt.strftime('%Y-%m-%dT%H:%M:%S')
            except ValueError:
                pass
        
        # Extract day number
        day_match = re.search(r'\(Day\s+(\d+)\)', text)
        if day_match:
            result['day'] = int(day_match.group(1))
        
        return result
    
    def _scrape_subscription_table(self, soup: BeautifulSoup) -> tuple[Dict, Dict]:
        """
        Extract subscription data from the main table
        
        Returns:
            Tuple of (subscription_status, shares_details)
        """
        subscription_status = {}
        shares_details = {}
        
        tables = soup.find_all('table', class_='table')
        if not tables:
            logger.debug("Subscription table not found")
            return subscription_status, shares_details
        
        main_table = tables[0]
        tbody = main_table.find('tbody')
        if not tbody:
            return subscription_status, shares_details
        
        rows = tbody.find_all('tr')
        
        for row in rows:
            cells = row.find_all('td')
            if len(cells) < 6:
                continue
            
            # Extract category name
            category_text = clean_text(cells[0].get_text()).lower()
            
            # Determine category key
            category_key = None
            
            if 'qib (ex anchor)' in category_text or 'qib (ex-anchor)' in category_text:
                category_key = 'QIB_ex_anchor'
            elif 'bnii' in category_text or ('nii' in category_text and '>₹10l' in category_text):
                category_key = 'NII_big'
            elif 'snii' in category_text or ('nii' in category_text and '<₹10l' in category_text):
                category_key = 'NII_small'
            elif 'nii' in category_text and 'individual' not in category_text:
                category_key = 'NII'
            elif 'anchor' in category_text:
                category_key = 'anchor'
            elif 'individual investors' in category_text:
                category_key = 'individual_investors'
            elif 'total' in category_text:
                category_key = 'total'
            
            if not category_key:
                continue
            
            # Extract values
            subscription = parse_number(cells[1].get_text())
            shares_offered = parse_number(cells[2].get_text())
            shares_bid = parse_number(cells[3].get_text())
            total_amount = parse_number(cells[4].get_text())
            applications = parse_number(cells[5].get_text())
            
            # Add to subscription status (for non-total categories)
            if category_key != 'total':
                subscription_status[category_key] = subscription if subscription is not None else 0.0
            
            # Add to shares details
            shares_details[category_key] = {
                'shares_offered': shares_offered,
                'shares_bid': shares_bid,
                'total_amount_cr': total_amount,
                'applications': applications
            }
        
        return subscription_status, shares_details
    
    def _scrape_day_wise_subscription(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Extract day-wise subscription details from the second table
        """
        day_wise_data = []
        
        tables = soup.find_all('table', class_='table')
        if len(tables) < 2:
            logger.debug("Day-wise subscription table not found")
            return day_wise_data
        
        day_table = tables[1]
        tbody = day_table.find('tbody')
        if not tbody:
            return day_wise_data
        
        rows = tbody.find_all('tr')
        
        for row in rows:
            cells = row.find_all('td')
            if len(cells) < 7:
                continue
            
            # Extract date and day
            date_text = clean_text(cells[0].get_text())
            date_match = re.search(r'([A-Za-z]+\s+\d+)', date_text)
            day_match = re.search(r'Day\s+(\d+)', date_text)
            
            day_data = {
                'date': date_match.group(1) if date_match else date_text,
                'day': int(day_match.group(1)) if day_match else None,
                'QIB_ex_anchor': parse_number(cells[1].get_text()) or 0.0,
                'NII': parse_number(cells[2].get_text()) or 0.0,
                'NII_big': parse_number(cells[3].get_text()) or 0.0,
                'NII_small': parse_number(cells[4].get_text()) or 0.0,
                'individual_investors': parse_number(cells[5].get_text()) or 0.0,
                'total': parse_number(cells[6].get_text()) or 0.0
            }
            
            day_wise_data.append(day_data)
        
        return day_wise_data
    
    def _extract_notes(self, soup: BeautifulSoup) -> List[str]:
        """Extract notes/disclaimers from the page"""
        notes = []
        
        note_list = soup.find('ul', style=re.compile(r'list-style-type:\s*none'))
        if note_list:
            for li in note_list.find_all('li'):
                note_text = clean_text(li.get_text())
                note_text = re.sub(r'^\*+\s*:\s*', '', note_text)
                if note_text:
                    notes.append(note_text)
        
        return notes
    
    def _extract_image_info(self, soup: BeautifulSoup) -> Optional[Dict]:
        """Extract subscription image information"""
        img_tag = soup.find('img', id='shareImageTag')
        if img_tag:
            return {
                'src': img_tag.get('src', ''),
                'title': img_tag.get('title', '')
            }
        return None
    
    def scrape_subscription(self, ipo_id: str, company_name: Optional[str] = None) -> Optional[Dict]:
        """
        Scrape subscription data for an IPO
        
        Args:
            ipo_id: IPO ID number
            company_name: Optional company name
            
        Returns:
            Dictionary containing subscription data or None if failed
        """
        url = get_subscription_url(ipo_id)
        return self.scrape_from_url(url, company_name)
    
    def scrape_from_url(self, url: str, company_name: Optional[str] = None) -> Optional[Dict]:
        """
        Scrape subscription data from a URL
        
        Args:
            url: Subscription page URL
            company_name: Optional company name
            
        Returns:
            Dictionary containing subscription data or None if failed
        """
        logger.debug(f"Fetching subscription: {url}")
        
        # Add delay
        self.rate_limiter.wait()
        
        try:
            response = self.session_manager.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Extract company name from h2 if not provided
            if not company_name:
                h2 = soup.find('h2', itemprop='about')
                if h2:
                    company_name = clean_text(h2.get_text()).replace('IPO Subscription Status Live', '').strip()
            
            # Parse subscription summary text
            summary_p = soup.find('p')
            subscription_info = self._parse_subscription_text(summary_p.get_text() if summary_p else '')
            
            # Extract subscription table data
            subscription_status, shares_details = self._scrape_subscription_table(soup)
            
            # Extract day-wise subscription
            day_wise_data = self._scrape_day_wise_subscription(soup)
            
            # Extract notes
            notes = self._extract_notes(soup)
            
            # Extract image info
            image_info = self._extract_image_info(soup)
            
            # Build the result
            result = {
                'name': company_name or 'Unknown',
                'subscription_text': subscription_info['subscription_text'],
                'subscription_status': {
                    'overall': subscription_info['overall_subscription'],
                    'categories': subscription_status
                },
                'timestamp': subscription_info['timestamp'],
                'day': subscription_info['day'],
                'shares_details': shares_details,
                'day_wise_subscription': day_wise_data,
                'notes': notes,
                'actions': [
                    {'type': 'reload', 'title': 'Reload Subscription', 'icon': 'fa-refresh'},
                    {'type': 'share', 'title': 'Share Subscription', 'icon': 'fa-share-alt'},
                    {'type': 'download_image', 'title': 'Download Subscription', 'icon': None}
                ]
            }
            
            if image_info:
                result['image'] = image_info
            
            return result
            
        except Exception as e:
            logger.error(f"Error scraping subscription: {e}")
            return None
    
    def scrape_all_subscriptions(self, ipo_list: List[Dict]) -> List[Dict]:
        """
        Scrape subscription data for multiple IPOs
        
        Args:
            ipo_list: List of IPO records with company_url
            
        Returns:
            List of subscription data records
        """
        results = []
        failed_ipos = []
        
        total_ipos = len(ipo_list)
        
        logger.info(f"Starting batch subscription scraping for {total_ipos} IPOs...")
        
        for idx, ipo in enumerate(ipo_list, 1):
            company_name = ipo.get('company_name', 'Unknown')
            company_url = ipo.get('company_url', '')
            
            logger.info(f"[{idx}/{total_ipos}] {company_name}")
            
            # Extract IPO ID from company URL
            match = re.search(r'/ipo/[^/]+/(\d+)/?', company_url)
            if not match:
                logger.warning(f"Could not extract IPO ID from URL: {company_url}")
                failed_ipos.append(company_name)
                continue
            
            ipo_id = match.group(1)
            
            # Scrape the data
            subscription_data = self.scrape_subscription(ipo_id, company_name)
            
            if subscription_data:
                result_entry = {
                    'company_name': company_name,
                    'company_url': company_url,
                    'ipo_id': ipo_id,
                    'subscription_url': get_subscription_url(ipo_id),
                    'subscription_data': subscription_data
                }
                results.append(result_entry)
                logger.info(f"  ✓ Successfully scraped subscription data")
            else:
                failed_ipos.append(company_name)
                logger.warning(f"  ✗ Failed to scrape subscription data")
        
        logger.info(f"\nScraping Summary: {len(results)}/{total_ipos} successful")
        if failed_ipos:
            logger.warning(f"Failed IPOs: {', '.join(failed_ipos)}")
        
        return results


def scrape_subscription(ipo_id: str) -> Optional[Dict]:
    """Convenience function to scrape subscription"""
    scraper = SubscriptionScraper()
    return scraper.scrape_subscription(ipo_id)


def get_subscription_scraper() -> SubscriptionScraper:
    """Get subscription scraper instance"""
    return SubscriptionScraper()


if __name__ == '__main__':
    # Test the scraper
    test_ipo_id = "2274"  # Brandman Retail
    
    scraper = SubscriptionScraper()
    data = scraper.scrape_subscription(test_ipo_id, "Brandman Retail")
    
    if data:
        print(f"\nSubscription Data for {data['name']}:")
        print(f"  Overall: {data['subscription_status']['overall']}x")
        print(f"  Timestamp: {data['timestamp']}")
        print(f"  Day: {data['day']}")
        print(f"  Categories: {list(data['subscription_status']['categories'].keys())}")
    else:
        print("Failed to scrape subscription data")
