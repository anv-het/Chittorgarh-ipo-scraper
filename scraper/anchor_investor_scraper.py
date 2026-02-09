"""
Anchor Investor Scraper Module
Scrapes anchor investor data and company information from Chittorgarh IPO pages
"""

import re
from datetime import datetime
from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup, Tag

from config import get_config
from utils.logger import get_logger
from utils.session_manager import get_session_manager
from utils.rate_limiter import get_rate_limiter

logger = get_logger('anchor_investor_scraper')


def clean_text(text: Optional[str]) -> str:
    """Clean text by removing extra whitespace"""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text).strip()


def parse_number(text: Optional[str]) -> Optional[int | float]:
    """Parse numbers from text, removing commas"""
    if not text:
        return None
    cleaned = text.strip().replace(',', '')
    try:
        if '.' not in cleaned:
            return int(cleaned)
        else:
            return float(cleaned)
    except ValueError:
        return text


def parse_date(date_str: Optional[str]) -> Optional[str]:
    """Parse date strings to ISO format"""
    if not date_str:
        return None
    
    date_str = date_str.strip()
    
    date_formats = [
        '%a, %b %d, %Y',   # Fri, Dec 19, 2025
        '%B %d, %Y',       # December 19, 2025
        '%d %B %Y',        # 19 December 2025
        '%d-%m-%Y',        # 19-12-2025
        '%Y-%m-%d',        # 2025-12-19
    ]
    
    for fmt in date_formats:
        try:
            parsed_date = datetime.strptime(date_str, fmt)
            return parsed_date.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    return date_str


class AnchorInvestorScraper:
    """
    Scraper for anchor investor data and company information
    """
    
    def __init__(self):
        self.config = get_config()
        self.session_manager = get_session_manager()
        self.rate_limiter = get_rate_limiter()
    
    def scrape_anchor_investors(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """
        Extract anchor investor information from the page
        
        Args:
            soup: BeautifulSoup object of the IPO page
            
        Returns:
            Dictionary containing anchor investor data
        """
        anchor_data = {}
        
        # Find the anchor investors section
        # Note: Can't use string= parameter because h2 may contain HTML comments
        anchor_section = None
        for h2 in soup.find_all('h2'):
            h2_text = h2.get_text().strip().lower()
            if 'anchor' in h2_text and 'investor' in h2_text:
                anchor_section = h2
                break
        
        if not anchor_section:
            logger.debug("Anchor Investors section not found")
            return anchor_data
        
        # Get the parent card containing all the data
        card = anchor_section.find_parent('div', class_='card')
        
        if not card:
            logger.debug("Could not find anchor investors card")
            return anchor_data
        
        # Extract company name from the paragraph text
        paragraph = card.find('p')
        if paragraph:
            text = paragraph.get_text()
            
            # Extract company name (text before "IPO")
            company_match = re.search(r'(.*?)\s+IPO', text)
            if company_match:
                anchor_data['company'] = company_match.group(1).strip()
            
            # Extract total raise amount (space after ₹ is optional)
            raise_match = re.search(r'raises\s*₹\s*([\d.]+)\s*crore', text, re.IGNORECASE)
            if raise_match:
                anchor_data['total_raise_crore'] = float(raise_match.group(1))
            
            # Extract anchor bid date
            bid_date_match = re.search(r'Anchor bid date is\s+(.*?)\.', text)
            if bid_date_match:
                anchor_data['anchor_bid_date'] = parse_date(bid_date_match.group(1))
            
            # Extract PDF link
            pdf_link = paragraph.find('a', string=re.compile(r'.*Anchor Investors Letter.*'))
            if pdf_link and pdf_link.get('href'):
                href = pdf_link['href']
                if href.startswith('http'):
                    anchor_data['anchor_investors_letter_pdf'] = href
                else:
                    anchor_data['anchor_investors_letter_pdf'] = f"https://www.chittorgarh.net{href}"
        
        # Extract table data
        table = card.find('table')
        if table:
            rows = table.find_all('tr')
            
            for row in rows:
                cells = row.find_all('td')
                if len(cells) == 2:
                    label = cells[0].get_text(strip=True)
                    value = cells[1].get_text(strip=True)
                    
                    if 'Bid Date' in label and 'lock-in' not in label.lower():
                        anchor_data['bid_date'] = parse_date(value)
                    elif 'Shares Offered' in label:
                        anchor_data['shares_offered'] = parse_number(value)
                    elif 'Anchor Portion' in label and '₹ Cr' in label:
                        anchor_data['anchor_portion_cr'] = float(value)
                    elif '50% shares' in label and '30 Days' in label:
                        if 'lock_in_period' not in anchor_data:
                            anchor_data['lock_in_period'] = {}
                        anchor_data['lock_in_period']['50_percent_end_date_30_days'] = parse_date(value)
                    elif 'remaining shares' in label and '90 Days' in label:
                        if 'lock_in_period' not in anchor_data:
                            anchor_data['lock_in_period'] = {}
                        anchor_data['lock_in_period']['remaining_90_days_end_date'] = parse_date(value)
        
        # Extract anchor investors list link
        list_link = card.find('a', string=re.compile(r'.*Anchor Investors List.*'))
        if list_link and list_link.get('href'):
            anchor_data['anchor_investors_list_link'] = list_link['href']
        
        return anchor_data
    
    def scrape_about_company(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """
        Extract company information from the about section
        
        Args:
            soup: BeautifulSoup object of the IPO page
            
        Returns:
            Dictionary containing company information
        """
        company_data = {}
        
        # Find the about company section
        about_section = soup.find('div', id='about-company-section')
        
        if not about_section:
            logger.debug("About Company section not found")
            return company_data
        
        # Get company name from h2
        h2 = about_section.find('h2')
        if h2:
            company_name = h2.get_text(strip=True)
            company_name = re.sub(r'^About\s+', '', company_name)
            company_data['company_name'] = company_name
        
        # Get the summary div
        summary_div = about_section.find('div', id='ipoSummary')
        
        if not summary_div:
            logger.debug("IPO Summary div not found")
            return company_data
        
        # Extract all paragraph text
        paragraphs = summary_div.find_all('p')
        description_parts = []
        
        for p in paragraphs:
            text = p.get_text(strip=True)
            if text == 'Competitive Strength:':
                break
            description_parts.append(text)
        
        company_data['description'] = clean_text(' '.join(description_parts))
        
        # Extract competitive strengths
        strengths = []
        ul = summary_div.find('ul')
        if ul:
            for li in ul.find_all('li'):
                strength = clean_text(li.get_text(strip=True))
                strengths.append(strength)
        
        company_data['competitive_strengths'] = strengths
        
        # Extract specific details using regex
        full_text = summary_div.get_text()
        
        # Extract incorporation year
        year_match = re.search(r'Incorporated in (\d{4})', full_text)
        if year_match:
            company_data['incorporated_year'] = int(year_match.group(1))
        
        # Extract brand name
        brand_match = re.search(r'brand name\s+["""]([^"""]+)["""]', full_text)
        if brand_match:
            company_data['brand_name'] = brand_match.group(1)
        
        # Extract location
        location_match = re.search(r'manufacturing unit is situated in ([^.]+)', full_text)
        if location_match:
            company_data['manufacturing_location'] = location_match.group(1).strip()
        
        # Extract employee count
        employee_match = re.search(r'they had (\d+) employees', full_text)
        if employee_match:
            company_data['employee_count'] = int(employee_match.group(1))
        
        # Extract employee count date
        employee_date_match = re.search(r'As of (\d+ \w+ \d{4}), they had', full_text)
        if employee_date_match:
            company_data['employee_count_as_of'] = employee_date_match.group(1)
        
        return company_data
    
    def scrape_from_url(self, url: str) -> Dict[str, Any]:
        """
        Scrape anchor investor and company data from a live URL
        
        Args:
            url: URL to the IPO page
            
        Returns:
            Dictionary containing anchor investor and company data
        """
        logger.debug(f"Fetching: {url}")
        
        # Add delay
        self.rate_limiter.wait()
        
        # Fetch HTML
        try:
            response = self.session_manager.get(url)
            response.raise_for_status()
        except Exception as e:
            logger.error(f"Failed to fetch URL: {e}")
            return {}
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract anchor investors data
        anchor_data = self.scrape_anchor_investors(soup)
        
        # Extract company information
        company_data = self.scrape_about_company(soup)
        
        # Build result - only include anchor_investors if data exists
        result = {}
        
        has_anchor_data = (
            anchor_data.get('total_raise_crore') is not None or
            anchor_data.get('anchor_bid_date') is not None or
            anchor_data.get('shares_offered') is not None or
            anchor_data.get('anchor_portion_cr') is not None or
            anchor_data.get('anchor_investors_letter_pdf') is not None or
            anchor_data.get('anchor_investors_list_link') is not None or
            (anchor_data.get('lock_in_period') and len(anchor_data.get('lock_in_period', {})) > 0)
        )
        
        if has_anchor_data:
            result["anchor_investors"] = {
                "total_raise_crore": anchor_data.get('total_raise_crore'),
                "anchor_bid_date": anchor_data.get('anchor_bid_date'),
                "shares_offered": anchor_data.get('shares_offered'),
                "anchor_portion_cr": anchor_data.get('anchor_portion_cr'),
                "lock_in_period": anchor_data.get('lock_in_period', {}),
                "anchor_investors_letter_pdf": anchor_data.get('anchor_investors_letter_pdf'),
                "anchor_investors_list_link": anchor_data.get('anchor_investors_list_link')
            }
        
        result["about_company"] = company_data
        
        return result


def scrape_anchor_investors(url: str) -> Dict[str, Any]:
    """Convenience function to scrape anchor investors"""
    scraper = AnchorInvestorScraper()
    return scraper.scrape_from_url(url)


def get_anchor_investor_scraper() -> AnchorInvestorScraper:
    """Get anchor investor scraper instance"""
    return AnchorInvestorScraper()


if __name__ == '__main__':
    # Test the scraper
    test_url = "https://www.chittorgarh.com/ipo/brandman-retail-ipo/2274/"
    
    scraper = AnchorInvestorScraper()
    data = scraper.scrape_from_url(test_url)
    
    print("\nScraped Data:")
    if 'anchor_investors' in data:
        print(f"  Anchor Raise: ₹{data['anchor_investors'].get('total_raise_crore')} Cr")
        print(f"  Shares Offered: {data['anchor_investors'].get('shares_offered')}")
    
    if 'about_company' in data:
        print(f"  Company: {data['about_company'].get('company_name')}")
        print(f"  Incorporated: {data['about_company'].get('incorporated_year')}")
