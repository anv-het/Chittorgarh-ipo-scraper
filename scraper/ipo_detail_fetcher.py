"""
IPO Detail Fetcher Module
Fetches detailed IPO data from Chittorgarh IPO detail pages
"""

import re
from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup, Tag

from config import get_config
from utils.logger import get_logger
from utils.session_manager import get_session_manager
from utils.rate_limiter import get_rate_limiter
from utils.url_utils import make_absolute_url

logger = get_logger('ipo_detail_fetcher')


def clean_text(text: Optional[str]) -> str:
    """Clean and normalize text"""
    if not text:
        return ''
    # Remove non-printable characters
    text = ''.join(char if char.isprintable() or char in '\n\t' else ' ' for char in text)
    # Normalize whitespace
    return ' '.join(text.strip().split())


def extract_table_data(table: Optional[Tag]) -> List[Dict[str, str]]:
    """Extract data from HTML table"""
    if not table:
        return []
    
    result = []
    rows = table.find_all('tr')
    if not rows:
        return []
    
    # Get headers from first row
    headers = [clean_text(th.get_text()) for th in rows[0].find_all(['th', 'td'])]
    headers = [h for h in headers if h]
    
    # Get data rows
    for row in rows[1:]:
        cols = row.find_all(['td', 'th'])
        row_data = {}
        valid_row = False
        
        for i, col in enumerate(cols):
            if i < len(headers) and headers[i]:
                row_data[headers[i]] = clean_text(col.get_text())
                if row_data[headers[i]]:
                    valid_row = True
            elif i >= len(headers):
                row_data[f"col_{i}"] = clean_text(col.get_text())
                if row_data[f"col_{i}"]:
                    valid_row = True
        
        if row_data and valid_row:
            result.append(row_data)
    
    return result


class IPODetailFetcher:
    """
    Fetches detailed IPO information from Chittorgarh IPO pages
    """
    
    def __init__(self):
        self.config = get_config()
        self.session_manager = get_session_manager()
        self.rate_limiter = get_rate_limiter()
    
    def _find_header(self, soup: BeautifulSoup, pattern: str) -> Optional[Tag]:
        """Helper to find headers ignoring HTML comments"""
        for h2 in soup.find_all(['h2', 'h3']):
            if h2 and re.search(pattern, h2.get_text(), re.IGNORECASE):
                return h2
        return None
    
    def fetch_ipo_details(self, ipo_url: str) -> Dict[str, Any]:
        """
        Fetch complete IPO details from the detail page
        
        Args:
            ipo_url: URL to the IPO detail page
            
        Returns:
            Dictionary containing all scraped IPO data
        """
        data = {
            'url': ipo_url,
            'scraped_success': False
        }
        
        # Determine URLs for main page and subscription page
        if '/ipo_subscription/' in ipo_url:
            subscription_url = ipo_url
            main_url = ipo_url.replace('/ipo_subscription/', '/ipo/')
        else:
            main_url = ipo_url
            subscription_url = ipo_url.replace('/ipo/', '/ipo_subscription/') if '/ipo/' in ipo_url else ipo_url
        
        data['subscription_url'] = subscription_url
        
        # Add delay before request
        self.rate_limiter.wait()
        
        # Fetch main page
        try:
            logger.debug(f"Fetching main page: {main_url}")
            response = self.session_manager.get(main_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract all sections
            self._extract_tabs(soup, data)
            self._extract_intro(soup, data)
            self._extract_card_data(soup, data)
            self._extract_ipo_details_table(soup, data)
            self._extract_timetable(soup, data)
            self._extract_reservation(soup, data)
            self._extract_lot_size(soup, data)
            self._extract_financials(soup, data)
            self._extract_objectives(soup, data)
            self._extract_kpi(soup, data)
            self._extract_review(soup, data)
            self._extract_registrar(soup, data)
            self._extract_lead_managers(soup, data)
            self._extract_contact_details(soup, data)
            self._extract_shares_offered(soup, data)
            
            data['scraped_success'] = True
            
        except Exception as e:
            logger.error(f"Error scraping main page: {e}")
        
        # Fetch subscription page
        try:
            self.rate_limiter.wait()
            logger.debug(f"Fetching subscription page: {subscription_url}")
            
            r_sub = self.session_manager.get(subscription_url)
            if r_sub.status_code == 200:
                soup_sub = BeautifulSoup(r_sub.content, 'html.parser')
                self._extract_subscription_data(soup_sub, data)
                
        except Exception as e:
            logger.warning(f"Error scraping subscription page: {e}")
        
        return data
    
    def _extract_tabs(self, soup: BeautifulSoup, data: Dict):
        """Extract navigation tabs from live page structure"""
        tabs = []
        
        flex_container = soup.find('div', class_='d-flex flex-wrap gap-2')
        if not flex_container:
            data['tabs_links'] = {"tabs": tabs}
            return
        
        for tab_div in flex_container.find_all('div', recursive=False):
            dropdown = tab_div.find('div', class_='dropdown')
            if dropdown:
                dropdown_toggle = dropdown.find('a', class_='dropdown-toggle')
                dropdown_menu = dropdown.find('ul', class_='dropdown-menu')
                
                if dropdown_toggle and dropdown_menu:
                    dropdown_items = []
                    for li in dropdown_menu.find_all('li'):
                        link = li.find('a')
                        if link:
                            dropdown_items.append({
                                "label": clean_text(link.get_text()),
                                "href": link.get('href', ''),
                                "external": link.get('target') == '_blank'
                            })
                    
                    tabs.append({
                        "label": clean_text(dropdown_toggle.get_text()),
                        "type": "dropdown",
                        "items": dropdown_items
                    })
            else:
                link = tab_div.find('a', class_='ipo-tab')
                if link:
                    label = clean_text(link.get_text())
                    if label:
                        tab_data = {
                            "label": label,
                            "title": link.get('title', ''),
                            "href": link.get('href', ''),
                            "active": 'activeTab' in link.get('class', []),
                            "external": link.get('target') == '_blank'
                        }
                        tabs.append(tab_data)
        
        data['tabs_links'] = {"tabs": tabs}
    
    def _extract_ipo_details_table(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Details table - flattened with _table suffix on keys"""
        result = {}
        
        h2_tags = soup.find_all('h2', class_='section-title')
        
        for h2 in h2_tags:
            section_text = clean_text(h2.get_text(separator=' '))
            
            if re.search(r'IPO\s*Details$', section_text):
                parent_row = h2.find_parent('div', class_='row')
                if not parent_row:
                    continue
                
                tables = parent_row.find_all('table', class_='table')
                
                if len(tables) >= 2:
                    # First table - IPO Details
                    rows = tables[0].find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) == 2:
                            key = clean_text(cells[0].get_text()).replace(' ', '_').replace('.', '').replace(':', '') + '_table'
                            value = clean_text(cells[1].get_text())
                            result[key] = value
                    
                    # Second table - Issue Size and Shareholding
                    rows = tables[1].find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) == 2:
                            key_raw = clean_text(cells[0].get_text())
                            value = clean_text(cells[1].get_text())
                            
                            if "Market Maker" in key_raw:
                                parts = value.split('|')
                                result["Reserved_for_Market_Maker_table"] = {
                                    "Shares": clean_text(parts[0]) if len(parts) > 0 else "",
                                    "Market_Maker": clean_text(parts[1]) if len(parts) > 1 else ""
                                }
                            else:
                                key = key_raw.replace(' ', '_') + '_table'
                                result[key] = value
                
                break
        
        data['IPO_Details_table'] = result
    
    def _extract_timetable(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO timetable from live page"""
        timetable = {}
        
        timetable_box = soup.find('div', class_='company-ratios')
        if not timetable_box:
            data['ipoTimetable'] = timetable
            return
        
        ul = timetable_box.find('ul', class_='top-ratios')
        if not ul:
            data['ipoTimetable'] = timetable
            return
        
        label_map = {
            'IPO Open': 'ipoOpen',
            'IPO Close': 'ipoClose',
            'Allotment': 'allotment',
            'Refund': 'refund',
            'Credit of Shares': 'creditOfShares',
            'Listing': 'listing'
        }
        
        for li in ul.find_all('li'):
            spans = li.find_all('span')
            if len(spans) >= 2:
                label_link = spans[0].find('a')
                if label_link:
                    label = clean_text(label_link.get_text())
                    link = label_link.get('href', '')
                else:
                    label = clean_text(spans[0].get_text())
                    link = ''
                
                date = clean_text(spans[1].get_text())
                
                key = label_map.get(label, label.replace(' ', '').replace('IPO', 'ipo'))
                key = key[0].lower() + key[1:] if key else ''
                
                if key:
                    timetable[key] = {
                        "label": label,
                        "date": date,
                        "link": link
                    }
        
        full_link = timetable_box.find('a', title='IPOs Timetable')
        if full_link:
            timetable["fullTimetableLink"] = full_link.get('href', '')
        
        data['ipoTimetable'] = timetable
    
    def _extract_objectives(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Objects of the Issue"""
        objectives = []
        
        h2_tags = soup.find_all('h2', class_='section-title')
        
        for h2 in h2_tags:
            section_text = clean_text(h2.get_text())
            
            if "Object" in section_text and "Issue" in section_text:
                parent = h2.find_parent('div', class_='row')
                if not parent:
                    continue
                
                table = parent.find('table', class_='table')
                if not table:
                    continue
                
                tbody = table.find('tbody')
                rows = tbody.find_all('tr') if tbody else table.find_all('tr')
                
                for row in rows:
                    cells = row.find_all('td')
                    
                    if not cells or len(cells) < 2:
                        continue
                    
                    first_cell_text = clean_text(cells[0].get_text())
                    if first_cell_text.isdigit():
                        if len(cells) >= 3:
                            obj_id = int(first_cell_text)
                            description = clean_text(cells[1].get_text())
                            amount_text = clean_text(cells[2].get_text())
                        elif len(cells) == 2:
                            obj_id = int(first_cell_text)
                            description = clean_text(cells[1].get_text())
                            amount_text = ""
                        else:
                            continue
                    else:
                        obj_id = len(objectives) + 1
                        description = clean_text(cells[0].get_text())
                        amount_text = clean_text(cells[1].get_text())
                    
                    amount = None
                    if amount_text and amount_text != '-':
                        try:
                            clean_amount = amount_text.replace('₹', '').replace(',', '').strip()
                            amount = float(clean_amount)
                        except Exception:
                            pass
                    
                    objectives.append({
                        "id": obj_id,
                        "description": description,
                        "estimated_amount_cr": amount
                    })
                
                break
        
        data['IPO_Objects'] = objectives
    
    def _extract_intro(self, soup: BeautifulSoup, data: Dict):
        """Extract intro/description"""
        mobile_readmore = soup.find(class_='mobile-readmore')
        if mobile_readmore:
            data['company_intro'] = clean_text(mobile_readmore.get_text(separator=' '))
        else:
            data['company_intro'] = ''
    
    def _extract_card_data(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Open, Close, Price Band, Market Cap from cards"""
        all_cards = soup.find_all('div', class_='card')
        for card in all_cards:
            header = card.find('p', class_='text-muted')
            value = card.find('p', class_='fs-5')
            if header and value:
                header_text = clean_text(header.get_text()).lower()
                value_text = clean_text(value.get_text())
                
                if 'ipo open' in header_text:
                    data['ipo_open'] = value_text
                elif 'ipo close' in header_text:
                    data['ipo_close'] = value_text
                elif 'price band' in header_text:
                    data['price_band'] = value_text
                elif 'market cap' in header_text:
                    data['market_cap'] = value_text
    
    def _extract_reservation(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Reservation data"""
        section = self._find_header(soup, r'IPO Reservation')
        data['ipo_reservation'] = {}
        
        if section:
            parent = section.find_parent()
            if parent:
                p = parent.find('p')
                data['ipo_reservation']['description'] = clean_text(p.get_text()) if p else ''
                
                table = parent.find('table')
                data['ipo_reservation']['breakdown'] = extract_table_data(table) if table else []
    
    def _extract_lot_size(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Lot Size data"""
        section = self._find_header(soup, r'IPO Lot Size')
        data['ipo_lot_size'] = {}
        
        if section:
            parent = section.find_parent()
            if parent:
                p = parent.find('p')
                data['ipo_lot_size']['description'] = clean_text(p.get_text()) if p else ''
                
                table = parent.find('table')
                data['ipo_lot_size']['lot_details'] = extract_table_data(table) if table else []
    
    def _extract_financials(self, soup: BeautifulSoup, data: Dict):
        """Extract Company Financials"""
        data['company_financials'] = {'amount_unit': '', 'data': []}
        
        financials_section = self._find_header(soup, r'Company\s*Financials')
        if financials_section:
            parent = financials_section.find_parent()
            table = parent.find('table', id='financialTable') if parent else None
            
            if table:
                tfoot = table.find('tfoot')
                if tfoot:
                    data['company_financials']['amount_unit'] = clean_text(tfoot.get_text())
                
                table_data = extract_table_data(table)
                data['company_financials']['data'] = [
                    r for r in table_data 
                    if any(v for k, v in r.items() if k != 'Period Ended' and v)
                ]
    
    def _extract_kpi(self, soup: BeautifulSoup, data: Dict):
        """Extract Key Performance Indicators"""
        data['key_performance_indicators'] = []
        
        kpi_section = self._find_header(soup, r'Key\s*Performance')
        if kpi_section:
            parent_row = kpi_section.find_parent('div', class_='row')
            if parent_row:
                for table in parent_row.find_all('table'):
                    data['key_performance_indicators'].extend(extract_table_data(table))
    
    def _extract_review(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Review"""
        data['ipo_review'] = {}
        
        review_section = self._find_header(soup, r'IPO\s*Review')
        if review_section:
            parent_card = review_section.find_parent('div', class_='card')
            if parent_card:
                strong = parent_card.find('strong')
                if strong:
                    data['ipo_review']['reviewer'] = clean_text(strong.get_text()).replace('[', '').replace(']', '').strip()
                    summary_div = strong.find_next('div')
                    if summary_div:
                        data['ipo_review']['summary'] = clean_text(summary_div.get_text())
                
                rec_div = parent_card.find('div', id='recommendation')
                if rec_div:
                    table = rec_div.find('table')
                    data['ipo_review']['recommendations'] = extract_table_data(table) if table else []
    
    def _extract_registrar(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Registrar information"""
        data['ipo_registrar'] = {}
        
        registrar_section = self._find_header(soup, r'IPO\s*Registrar')
        if registrar_section:
            parent_card = registrar_section.find_parent('div', class_='card')
            if parent_card:
                name_link = parent_card.find('a', class_='registrar-name')
                if not name_link:
                    p = registrar_section.find_next('p')
                    if p:
                        name_link = p.find('a')
                
                if name_link:
                    data['ipo_registrar']['name'] = clean_text(name_link.get_text())
                
                ul = parent_card.find('ul', class_='registrar-info')
                if ul:
                    for cls, key in [('fa-phone', 'phone'), ('fa-envelope', 'email')]:
                        icon = ul.find('i', class_=cls)
                        if icon:
                            sibling = icon.find_next_sibling(string=True) or icon.find_next_sibling()
                            if sibling:
                                data['ipo_registrar'][key] = clean_text(
                                    sibling if isinstance(sibling, str) else sibling.get_text()
                                )
                    
                    web = ul.find('a', class_='registrar-website')
                    if web:
                        data['ipo_registrar']['website'] = web.get('href', '')
    
    def _extract_lead_managers(self, soup: BeautifulSoup, data: Dict):
        """Extract Lead Managers"""
        data['ipo_lead_managers'] = []
        
        lead_section = self._find_header(soup, r'Lead\s*Manager')
        if lead_section:
            parent_card = lead_section.find_parent('div', class_='card')
            if parent_card:
                list_tag = parent_card.find(['ol', 'ul'])
                if list_tag:
                    for li in list_tag.find_all('li'):
                        links = li.find_all('a')
                        if links:
                            name = clean_text(links[0].get_text())
                            if name and 'Past IPO Performance' not in name:
                                data['ipo_lead_managers'].append(name)
    
    def _extract_contact_details(self, soup: BeautifulSoup, data: Dict):
        """Extract Contact Details"""
        data['contact_details'] = {}
        
        contact_section = self._find_header(soup, r'Contact\s*Details')
        if contact_section:
            parent_card = contact_section.find_parent('div', class_='card')
            if parent_card:
                strong = parent_card.find('strong')
                if strong:
                    data['contact_details']['company_name'] = clean_text(strong.get_text()).replace(' Address', '')
                
                address_parts = []
                start_elem = strong if strong else contact_section
                for elem in start_elem.find_next_siblings('div'):
                    if 'registrar-info' in elem.get('class', []) or elem.find('ul'):
                        break
                    text = clean_text(elem.get_text())
                    if text and 'Contact Details' not in text:
                        address_parts.append(text)
                
                data['contact_details']['address'] = ', '.join(address_parts[:4])
                
                ul = parent_card.find('ul', class_='registrar-info')
                if ul:
                    for cls, key in [('fa-phone', 'phone'), ('fa-envelope', 'email')]:
                        icon = ul.find('i', class_=cls)
                        if icon:
                            sibling = icon.find_next_sibling(string=True) or icon.find_next_sibling()
                            if sibling:
                                data['contact_details'][key] = clean_text(
                                    sibling if isinstance(sibling, str) else sibling.get_text()
                                )
                    
                    web = ul.find('a', class_='registrar-website')
                    if web:
                        data['contact_details']['website'] = web.get('href', '')
    
    def _extract_shares_offered(self, soup: BeautifulSoup, data: Dict):
        """Extract IPO Shares Offered"""
        shares_h2 = soup.find('h2', string=re.compile(r'IPO Shares Offered', re.I))
        if shares_h2:
            table = shares_h2.find_next('table')
            if table:
                data['ipo_shares_offered'] = extract_table_data(table)
                return
        
        # Fallback
        for table in soup.find_all('table'):
            header_row = table.find('tr')
            header_txt = clean_text(header_row.get_text()).lower() if header_row else ""
            
            if 'category' in header_txt and 'shares offered' in header_txt:
                data['ipo_shares_offered'] = extract_table_data(table)
                break
    
    def _extract_subscription_data(self, soup: BeautifulSoup, data: Dict):
        """Extract subscription summary from subscription page"""
        tables = soup.find_all('table')
        
        for table in tables:
            headers_text = clean_text(table.find('tr').get_text()).lower() if table.find('tr') else ""
            
            if 'category' in headers_text and 'subscription' in headers_text:
                data['subscription_summary'] = extract_table_data(table)
            
            elif 'date' in headers_text and ('subscription' in headers_text or 'qib' in headers_text):
                data['anchor_investor_allocation'] = extract_table_data(table)
        
        # Fallbacks
        if 'subscription_summary' not in data and len(tables) > 0:
            data['subscription_summary'] = extract_table_data(tables[0])
        if 'anchor_investor_allocation' not in data and len(tables) > 1:
            data['anchor_investor_allocation'] = extract_table_data(tables[1])


def fetch_ipo_details(ipo_url: str) -> Dict[str, Any]:
    """Convenience function to fetch IPO details"""
    fetcher = IPODetailFetcher()
    return fetcher.fetch_ipo_details(ipo_url)


def get_ipo_detail_fetcher() -> IPODetailFetcher:
    """Get IPO detail fetcher instance"""
    return IPODetailFetcher()


if __name__ == '__main__':
    # Test the fetcher
    test_url = "https://www.chittorgarh.com/ipo/brandman-retail-ipo/2274/"
    
    fetcher = IPODetailFetcher()
    details = fetcher.fetch_ipo_details(test_url)
    
    print(f"\nFetched details for: {details.get('contact_details', {}).get('company_name', 'Unknown')}")
    print(f"Intro: {details.get('intro', '')[:100]}...")
    print(f"Price Band: {details.get('price_band')}")
    print(f"Market Cap: {details.get('market_cap')}")
