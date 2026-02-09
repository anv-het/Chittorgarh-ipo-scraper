"""
IPO News Fetcher Module
Fetches IPO news from Chittorgarh API
"""

import json
from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup

from config import get_config
from utils.logger import get_logger
from utils.session_manager import get_session_manager
from utils.rate_limiter import get_rate_limiter

logger = get_logger('news_fetcher')

NEWS_API_URL = "https://webnodejs.chittorgarh.com/cloud/ipo/news-read/{ipo_id}"

NEWS_API_HEADERS = {
    'accept': 'application/json, text/plain, */*',
    'accept-language': 'en-US,en;q=0.9',
    'origin': 'https://www.chittorgarh.com',
    'referer': 'https://www.chittorgarh.com/',
    'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-site',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36'
}


def _clean_html(html_text: Optional[str]) -> str:
    """Clean HTML content using BeautifulSoup"""
    if not html_text:
        return ""
    # Only parse if it looks like HTML (contains tags)
    if '<' in str(html_text) and '>' in str(html_text):
        soup = BeautifulSoup(str(html_text), 'html.parser')
        return soup.get_text(separator=' ', strip=True)
    return str(html_text).strip()


class IPONewsFetcher:
    """
    Fetches IPO news from Chittorgarh News API
    """

    def __init__(self):
        self.config = get_config()
        self.session_manager = get_session_manager()
        self.rate_limiter = get_rate_limiter()

    def fetch_news(self, ipo_id: Any, company_name: str = '') -> List[Dict[str, Any]]:
        """
        Fetch news for a specific IPO ID

        Args:
            ipo_id: The IPO ID from the API list
            company_name: Company name for building source URL

        Returns:
            List of news items
        """
        if not ipo_id:
            logger.warning("No ipo_id provided for news fetch")
            return []

        url = NEWS_API_URL.format(ipo_id=ipo_id)

        self.rate_limiter.wait()

        try:
            import requests
            response = requests.get(url, headers=NEWS_API_HEADERS, timeout=10)

            if response.status_code != 200:
                logger.warning(f"Status {response.status_code} for IPO ID {ipo_id}")
                return []

            if not response.text or response.text.strip() == '':
                logger.warning(f"Empty response for IPO ID {ipo_id}")
                return []

            try:
                json_data = response.json()
            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON for IPO ID {ipo_id}: {response.text[:200]}")
                return []

            return self._parse_news_data(ipo_id, company_name, json_data)

        except Exception as e:
            logger.error(f"Error fetching news for IPO ID {ipo_id}: {e}")
            return []

    def _parse_news_data(self, ipo_id: Any, company_name: str, json_data: Dict) -> List[Dict[str, Any]]:
        """Parse and normalize news data from JSON response"""
        news_items = []

        if not json_data or json_data.get('msg') != 1:
            return news_items

        # Build source URL from company name
        slug = company_name.lower().replace(' ', '-').replace('.', '').replace(',', '') if company_name else ''
        source_url_base = f'https://www.chittorgarh.com/ipo/{slug}/news/' if slug else ''

        # Parse ipoAlertsList
        alerts_list = json_data.get('ipoAlertsList', [])
        for alert in alerts_list:
            news_item = {
                'news_id': alert.get('id', ''),
                'news_title': _clean_html(alert.get('title', '')),
                'news_date': alert.get('date_posted', ''),
                'news_description': _clean_html(alert.get('alert_description', '')),
                'source': 'Chittorgarh IPO Alerts',
                'source_url': source_url_base
            }
            news_items.append(news_item)

        # Parse newList
        new_list = json_data.get('newList', [])
        for news in new_list:
            news_item = {
                'news_id': news.get('id', ''),
                'news_title': _clean_html(news.get('title', '')),
                'news_date': news.get('date_posted', ''),
                'news_description': _clean_html(news.get('description', '')),
                'source': 'Chittorgarh News',
                'source_url': news.get('url', '')
            }
            news_items.append(news_item)

        return news_items


def fetch_ipo_news(ipo_id: Any, company_name: str = '') -> List[Dict[str, Any]]:
    """Convenience function to fetch IPO news"""
    fetcher = IPONewsFetcher()
    return fetcher.fetch_news(ipo_id, company_name)


def get_news_fetcher() -> IPONewsFetcher:
    """Get news fetcher instance"""
    return IPONewsFetcher()


if __name__ == '__main__':
    # Test the news fetcher
    test_ipo_id = 2274
    test_company = "Brandman Retail Ltd."

    fetcher = IPONewsFetcher()
    news = fetcher.fetch_news(test_ipo_id, test_company)

    print(f"\nFetched {len(news)} news items for {test_company}")
    for item in news[:3]:
        print(f"  - {item['news_title']}")
