
=======================================================================================


this is you got this data is not perfect see i neviget from withc file witch mofle give te dfata ans also i attech here the how the actual we have to dformte the data for the each and evry ipo .

D:\scraping\ipo _scrap_chito\formated_sample_json_output.json thisis the sample expected output jason for the each and evry ipo output with formted and clen data in json so frist read this and under stood this.


now into teh this file we have many of the data so we have to from whre witch one data we gte from whitch ipo mofule and from whre we can get scrper logic and data this things bellow.


1. from the file : D:\scraping\ipo _scrap_chito\api_ipo_list_fetch.py this file we gte the all the list of the ipo and this can help to for the next procees and from teh this file we gte the data api list iof the data and give the colabration data is bellow  so plese check it : 

    "ipo_id": 2620,
    "company_name": "KRM Ayurveda Ltd. IPO",
    "company_url": "https://www.chittorgarh.com/ipo/krm-ayurveda-ipo/2620/",
    "api_open_date": "Wed, Jan 21, 2026",
    "api_close_date": "Fri, Jan 23, 2026",
    "api_listing_date": "Thu, Jan 29, 2026",
    "api_issue_price": "135.00",
    "api_issue_amount_cr": "77.49",
    "api_listing_at": "NSE SME",
    "api_lead_manager": "NEXGEN Financial Solutions",
    "api_lead_manager_url": "https://www.chittorgarh.com/report/ipo-lead-manager-review/112/477/",
    "api_logo_url": "https://www.chittorgarh.net/images/ipo/krm-ayurveda-ipo-logo.png",
    "api_scraped_at": "2026-02-04T17:54:41.959896",
    "local_logo_local_path": "D:\\scraping\\ipo _scrap_chito\\Chittorgarh-ipo-scraper\\logos\\KRM_Ayurveda_Ltd__IPO.png",

for you r sample i save this file ouput inyo the = D:\scraping\ipo _scrap_chito\api_ipo_list_data.json


2. tabs link :  this is the tabls link we get from the ipo_table_data_object_timetable_tabs_url.py this file have this logic code from here we get the module for the may ber the 

# code of the module :

def parse_tabs(soup):
    """
    Extract navigation tabs from live page structure
    Tabs are in: <div class="d-flex flex-wrap gap-2">
    """
    tabs = []
    
    # Find the d-flex container with ipo-tab links
    flex_container = soup.find('div', class_='d-flex flex-wrap gap-2')
    if not flex_container:
        return {"tabs": tabs}
    
    # Get all direct child divs
    for tab_div in flex_container.find_all('div', recursive=False):
        # Check for dropdown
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
            # Regular tab
            link = tab_div.find('a', class_='ipo-tab')
            if link:
                label = clean_text(link.get_text())
                # Skip empty labels
                if label:
                    tab_data = {
                        "label": label,
                        "title": link.get('title', ''),
                        "href": link.get('href', ''),
                        "active": 'activeTab' in link.get('class', []),
                        "external": link.get('target') == '_blank'
                    }
                    tabs.append(tab_data)
    
    return {"tabs": tabs}



this code for the tabls so we can use this as well for the tabs data get as well thi wil give the tabs data and we have ti firmnate this data as well.

# data expected like :

 "tabs_links": [
        {
            "label": "IPO Details",
            "title": "Accretion Nutraveda Ltd. Details",
            "href": "/ipo/accretion-nutraveda-ipo/2699/",
            "active": true,
            "external": false
        },
        {
            "label": "Messages",
            "title": "Accretion Nutraveda Ltd. Messages",
            "href": "/ipo/accretion-nutraveda-ipo/2699/#feedback",
            "active": false,
            "external": false
        },
        {
            "label": "GMP",
            "title": "Accretion Nutraveda Ltd. GMP",
            "href": "https://www.investorgain.com/chr-gmp/accretion-nutraveda-ipo/2699",
            "active": false,
            "external": true
        },
        {
            "label": "Docs",
            "type": "dropdown",
            "items": [
            {
                "label": "Final Prospectus",
                "href": "https://accretionnutraveda.com/wp-content/uploads/2026/02/Prospectus-of-Accretion-Nutraveda-Limited.pdf",
                "external": true
            },
            {
                "label": "RHP",
                "href": "https://www.sobhagyacapital.com/wp-content/uploads/2026/01/Final_RHP_Nutraveda_20.01.01.2026_22.45pm-Final-ROC_compressed.pdf",
                "external": true
            },
            {
                "label": "DRHP",
                "href": "https://www.bsesme.com/download/344576/SME_IPO%20InPrinciple/26.DRHP_Nutra_30.09.2025_20250930135710.pdf",
                "external": true
            },
            {
                "label": "Anchor Investor Link",
                "href": "https://www.chittorgarh.net/reports/anchor-investor/accretion-nutraveda-ipo-anchor-allocation-letter.pdf",
                "external": true
            }
            ]
        },
        {
            "label": "Subscription",
            "title": "Accretion Nutraveda Ltd. Subscription",
            "href": "/ipo_subscription/accretion-nutraveda-ipo/2699/",
            "active": false,
            "external": false
        },
        {
            "label": "Reviews",
            "title": "Accretion Nutraveda Ltd. Reviews",
            "href": "/ipo-recommendation/accretion-nutraveda-ipo/2699/",
            "active": false,
            "external": false
        },
        {
            "label": "Allotment",
            "title": "Accretion Nutraveda Ltd. Allotment",
            "href": "/ipo_allotment_status/accretion-nutraveda-ipo/2699/",
            "active": false,
            "external": false
        },
        {
            "label": "BoA",
            "title": "Accretion Nutraveda Ltd. BoA",
            "href": "/ipo_basis_of_allotment/accretion-nutraveda-ipo/2699/",
            "active": false,
            "external": false
        },
        {
            "label": "News",
            "title": "Accretion Nutraveda Ltd. News",
            "href": "/ipo_news/accretion-nutraveda-ipo/2699/",
            "active": false,
            "external": false
        },
        {
            "label": "Calc",
            "title": "Accretion Nutraveda Ltd. Calc",
            "href": "/ipo-hni-funding-cost-calculator/accretion-nutraveda-ipo/2699/",
            "active": false,
            "external": false
        }
    ],




3. about company into company this will be we gte from the file logic from the  "scraper_details_data.py" thisd file scrap so many of the data burt into the this we have to find the ,udule for the intro asnd the this rtabs data as well, 


"subscription_url": "https://www.chittorgarh.com/ipo_subscription/marushika-technology-ipo/2606/",
    "intro": "Marushika Technology IPO is a book build issue of ₹26.97 crores. The issue is entirely a fresh issue of 0.23 crore shares of ₹26.97 crore. Marushika Technology IPO opens for subscription on Feb 9, 2026 and closes on Feb 11, 2026. The allotment for the Marushika Technology IPO is expected to be finalized on Feb 12, 2026. Marushika Technology IPO will list on NSE SME with a tentative listing date fixed as Feb 16, 2026. Marushika Technology IPO price band is set at ₹111 to ₹117 per share. The lot size for an application is 1,200. The minimum amount of investment required by an individual investor ( retail ) is ₹2,80,800 (2,400 shares) (based on upper price). The minimum lot size for investment in HNI is 3 lots (3,600 shares), amounting to ₹4,21,200. NEXGEN Financial Solutions Pvt. Ltd. is the book running lead manager and Skyline Financial Services Pvt.Ltd. is the registrar of the issue. The Market Maker of the company is Nikunj Stock Brokers Ltd. . Refer to Marushika Technology IPO RHP for detailed Information.",
    "ipo_open": "Mon, Feb 9, 2026",
    "ipo_close": "Wed, Feb 11, 2026",
    "price_band": "₹111 to ₹117",
    "market_cap": "₹99.88 Cr",


# Intro
mobile_readmore = soup.find(class_='mobile-readmore')
if mobile_readmore:
    data['intro'] = clean_text(mobile_readmore.get_text(separator=' '))
else:
    data['intro'] = ''

# IPO Open, Close, Price Band, Market Cap
all_cards = soup.find_all('div', class_='card')
for card in all_cards:
    header = card.find('p', class_='text-muted')
    value = card.find('p', class_='fs-5')
    if header and value:
        header_text = clean_text(header.get_text()).lower()
        value_text = clean_text(value.get_text())
        if 'ipo open' in header_text: data['ipo_open'] = value_text
        elif 'ipo close' in header_text: data['ipo_close'] = value_text
        elif 'price band' in header_text: data['price_band'] = value_text
        elif 'market cap' in header_text: data['market_cap'] = value_text


# Sections with Tables
sections = [
    ('IPO Reservation', 'ipo_reservation', ['description', 'breakdown']),
    ('IPO Lot Size', 'ipo_lot_size', ['description', 'lot_details']),
]

for section_name, key, fields in sections:
        section = find_header(section_name)
        data[key] = {}
        if section:
            parent = section.find_parent()
            if 'description' in fields:
            p = parent.find('p')
            data[key]['description'] = clean_text(p.get_text()) if p else ''
            
            table_key = fields[-1] # Usually the last field is the table data
            table = parent.find('table')
            data[key][table_key] = extract_table_data(table) if table else []




4. IPO_Details_table this data we wil get frm the file name "ipo_table_data_object_timetable_tabs_url.py" this file have a logic for the scrap the detauils data table as well so from here we can scrap the this data also not this this code scrap the data and save like :
    "IPO_Details": {
      "IPO_Date": "28 to 30 Jan, 2026",
      "Listed_on": "Wed, Feb 4, 2026",
      "Face_Value": "₹10 per share",
      "Issue_Price": "₹73 per share",
      "Lot_Size": "1,600 Shares",
      "Sale_Type": "Fresh Capital",
      "Issue_Type": "Fixed Price IPO",
      "Listing_At": "BSE SME"
    },
    "Issue_Size_and_Shareholding": {
      "Total_Issue_Size": "40,00,000 shares (agg. up to ₹29 Cr)",
      "Reserved_for_Market_Maker": {
        "Shares": "2,00,000 shares (agg. up to ₹1 Cr)Sunflower Broking Pvt.Ltd.",
        "Market_Maker": ""
      },
      "Net_Offered_to_Public": "38,00,000 shares (agg. up to ₹28 Cr)",
      "Share_Holding_Pre_Issue": "94,40,000 shares",
      "Share_Holding_Post_Issue": "1,34,40,000 shares",
      "BSE_Script_Code": "544693",
      "ISIN": "INE163401016"
    },

we have to formate this data and after formated we gte like bellow data .

# data after formeted : we gte the data like :

"IPO_Details_table": {
    "IPO_Date_table": "28 to 30 Jan, 2026",
    "Listed_on_table": "Wed, Feb 4, 2026",
    "Face_Value_table": "₹10 per share",
    "Price_Band_table": "₹122 to ₹129",
    "Issue_Price_table": "₹129 per share",
    "Lot_Size_table": "1,000 Shares",
    "Sale_Type_table": "Fresh Capital",
    "Issue_Type_table": "Bookbuilding IPO",
    "Listing_At_table": "BSE SME",
    "Total_Issue_Size_table": "19,20,000 shares (agg. up to ₹25 Cr)",
    "Reserved_for_Market_Maker_table": "96,000 shares (agg. up to ₹1 Cr) Sunflower Broking Pvt. Ltd.",
    "Net_Offered_to_Public_table": "18,24,000 shares (agg. up to ₹24 Cr)",
    "Share_Holding_Pre_Issue_table": "53,20,000 shares",
    "Share_Holding_Post_Issue_table": "72,40,000 shares",
    "BSE_Script_Code_NSE_Symbol_table": "544694 / abc",
    "ISIN_table": "INE1KVQ01019"
},



# code into the file module : 

def parse_ipo_details(soup):
    """
    Extract IPO details from live page - section with "IPO Details" title
    """
    result = {}
    
    # Find all h2 section titles
    h2_tags = soup.find_all('h2', class_='section-title')
    
    for h2 in h2_tags:
        section_text = clean_text(h2.get_text())
        
        if section_text == "IPO Details":
            # Find the parent row
            parent_row = h2.find_parent('div', class_='row')
            if not parent_row:
                continue
            
            # Find all tables in this section
            tables = parent_row.find_all('table', class_='table')
            
            if len(tables) >= 2:
                # First table - IPO Details
                ipo_details = {}
                rows = tables[0].find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) == 2:
                        key = clean_text(cells[0].get_text()).replace(' ', '_').replace('.', '').replace(':', '')
                        value = clean_text(cells[1].get_text())
                        ipo_details[key] = value
                
                result["IPO_Details"] = ipo_details
                
                # Second table - Issue Size and Shareholding  
                issue_size = {}
                rows = tables[1].find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) == 2:
                        key = clean_text(cells[0].get_text())
                        value = clean_text(cells[1].get_text())
                        
                        if "Market Maker" in key:
                            # Split market maker info
                            parts = value.split('|')
                            issue_size["Reserved_for_Market_Maker"] = {
                                "Shares": clean_text(parts[0]) if len(parts) > 0 else "",
                                "Market_Maker": clean_text(parts[1]) if len(parts) > 1 else ""
                            }
                        else:
                            key_formatted = key.replace(' ', '_')
                            issue_size[key_formatted] = value
                
                result["Issue_Size_and_Shareholding"] = issue_size
            
            break
    
    return result






5. ipoTimetable this data hold th eipo importannt dates all th dates so this data mocule scraper logic hold nto the fgiole name "ipo_table_data_object_timetable_tabs_url.py" so fromk we can take the code for the this 

module code : 
def parse_timetable(soup):
    """
    Extract IPO timetable from live page
    The timetable is in a box with class 'company-ratios'
    """
    timetable = {}
    
    # Find the timetable box
    timetable_box = soup.find('div', class_='company-ratios')
    if not timetable_box:
        return {"ipoTimetable": timetable}
    
    # Find the list of timeline items
    ul = timetable_box.find('ul', class_='top-ratios')
    if not ul:
        return {"ipoTimetable": timetable}
    
    # Map label to camelCase keys
    label_map = {
        'IPO Open': 'ipoOpen',
        'IPO Close': 'ipoClose',
        'Allotment': 'allotment',
        'Refund': 'refund',
        'Credit of Shares': 'creditOfShares',
        'Listing': 'listing'
    }
    
    # Extract each timeline item
    for li in ul.find_all('li'):
        spans = li.find_all('span')
        if len(spans) >= 2:
            # First span contains the label with link
            label_link = spans[0].find('a')
            if label_link:
                label = clean_text(label_link.get_text())
                link = label_link.get('href', '')
            else:
                label = clean_text(spans[0].get_text())
                link = ''
            
            # Second span contains the date
            date = clean_text(spans[1].get_text())
            
            # Get the key for this item
            key = label_map.get(label, label.replace(' ', '').replace('IPO', 'ipo'))
            key = key[0].lower() + key[1:] if key else ''
            
            if key:
                timetable[key] = {
                    "label": label,
                    "date": date,
                    "link": link
                }
    
    # Add full timetable link if available
    full_link = timetable_box.find('a', title='IPOs Timetable')
    if full_link:
        timetable["fullTimetableLink"] = full_link.get('href', '')
    
    return {"ipoTimetable": timetable}



from the tghis data give use like :
    "ipoTimetable": {
      "ipoOpen": {
        "label": "IPO Open",
        "date": "Wed, Jan 28, 2026",
        "link": "/keyword/bid-offer-opening-date/272/"
      },
      "ipoClose": {
        "label": "IPO Close",
        "date": "Fri, Jan 30, 2026",
        "link": "/keyword/bid-offer-closing-date/274/"
      },
      "allotment": {
        "label": "Allotment",
        "date": "Mon, Feb 2, 2026",
        "link": "/keyword/tentative-allotment/118/"
      },
      "refund": {
        "label": "Refund",
        "date": "Tue, Feb 3, 2026",
        "link": "/keyword/initiation-of-refunds/1097/"
      },
      "creditOfShares": {
        "label": "Credit of Shares",
        "date": "Tue, Feb 3, 2026",
        "link": "/keyword/credit-of-shares-to-demat/1200/"
      },
      "listing": {
        "label": "Listing",
        "date": "Wed, Feb 4, 2026",
        "link": "/keyword/tentative-listing-date/220/"
      },
      "fullTimetableLink": "/report/ipo-list-by-time-table-and-lot-size/118/sme/"
    },



this data we save after formted data into the finel project outpult like :
     "ipoTimetable": {
      "ipoOpen": {
        "label": "IPO Open",
        "date": "Wed, Jan 28, 2026",
        "link": "/keyword/bid-offer-opening-date/272/"
      },
      "ipoClose": {
        "label": "IPO Close",
        "date": "Fri, Jan 30, 2026",
        "link": "/keyword/bid-offer-closing-date/274/"
      },
      "allotment": {
        "label": "Allotment",
        "date": "Mon, Feb 2, 2026",
        "link": "/keyword/tentative-allotment/118/"
      },
      "refund": {
        "label": "Refund",
        "date": "Tue, Feb 3, 2026",
        "link": "/keyword/initiation-of-refunds/1097/"
      },
      "creditOfShares": {
        "label": "Credit of Shares",
        "date": "Tue, Feb 3, 2026",
        "link": "/keyword/credit-of-shares-to-demat/1200/"
      },
      "listing": {
        "label": "Listing",
        "date": "Wed, Feb 4, 2026",
        "link": "/keyword/tentative-listing-date/220/"
      },
      "fullTimetableLink": "/report/ipo-list-by-time-table-and-lot-size/118/sme/"
    },


6. ipo_reservation this dsata we will get from the file "scraper_details_data.py"into the this fil we gte the logic code for the this data scrp so plese use this form te this file as well


code :
# Sections with Tables
sections = [
    ('IPO Reservation', 'ipo_reservation', ['description', 'breakdown']),
    ('IPO Lot Size', 'ipo_lot_size', ['description', 'lot_details']),
]

for section_name, key, fields in sections:
        section = find_header(section_name)
        data[key] = {}
        if section:
            parent = section.find_parent()
            if 'description' in fields:
            p = parent.find('p')
            data[key]['description'] = clean_text(p.get_text()) if p else ''
            
            table_key = fields[-1] # Usually the last field is the table data
            table = parent.find('table')
            data[key][table_key] = extract_table_data(table) if table else []


data from the this code we gte like :
    "ipo_reservation": {
      "description": "Marushika Technology IPO offers total 23,05,200 shares. Out of which 10,87,200 (47.16%) allocated to QIB, 4,35,600 (18.90%) allocated to QIB (Ex- Anchor), 3,31,200 (14.37%) allocated to NII 7,70,400 (33.42%) allocated to RII and 6,51,600 (28.27%) allocated to Anchor investors.",
      "breakdown": [
        {
          "Investor Category": "Market Maker Shares Offered",
          "Shares Offered": "1,16,400 (5.05%)"
        },
        {
          "Investor Category": "QIB Shares Offered",
          "Shares Offered": "10,87,200 (47.16%)"
        },
        {
          "Investor Category": "− Anchor Investor Shares Offered",
          "Shares Offered": "6,51,600 (28.27%)"
        },
        {
          "Investor Category": "− QIB (Ex. Anchor) Shares Offered",
          "Shares Offered": "4,35,600 (18.90%)"
        },
        {
          "Investor Category": "NII (HNI) Shares Offered",
          "Shares Offered": "3,31,200 (14.37%)"
        },
        {
          "Investor Category": "− bNII > ₹10L",
          "Shares Offered": "2,19,600 (9.53%)"
        },
        {
          "Investor Category": "− sNII < ₹10L",
          "Shares Offered": "1,11,600 (4.84%)"
        },
        {
          "Investor Category": "Retail Shares Offered",
          "Shares Offered": "7,70,400 (33.42%)"
        },
        {
          "Investor Category": "Total Shares Offered",
          "Shares Offered": "23,05,200 (100.00%)"
        }
      ]
    },

we have to save the this data as well same to same.



7. ipo_lot_size this dsata we will get from the file "scraper_details_data.py"into the this fil we gte the logic code for the this data scrp so plese use this form te this file as well from the this flile we gte the code for the this module code scraeper logic so we have to use this as well.

code of module :
# Sections with Tables
sections = [
    ('IPO Reservation', 'ipo_reservation', ['description', 'breakdown']),
    ('IPO Lot Size', 'ipo_lot_size', ['description', 'lot_details']),
]

for section_name, key, fields in sections:
        section = find_header(section_name)
        data[key] = {}
        if section:
            parent = section.find_parent()
            if 'description' in fields:
            p = parent.find('p')
            data[key]['description'] = clean_text(p.get_text()) if p else ''
            
            table_key = fields[-1] # Usually the last field is the table data
            table = parent.find('table')
            data[key][table_key] = extract_table_data(table) if table else []


this data we'll save output as it is in finel formted data file.



8. about_company this file code inot the fiole name "


code module like :

def scrape_about_company(soup):
    """Extract company information from the about section"""
    company_data = {}
    
    # Find the about company section
    about_section = soup.find('div', id='about-company-section')
    
    if not about_section:
        print("Warning: About Company section not found")
        return company_data
    
    # Get company name from h2
    h2 = about_section.find('h2')
    if h2:
        company_name = h2.get_text(strip=True)
        # Remove "About" prefix
        company_name = re.sub(r'^About\s+', '', company_name)
        company_data['company_name'] = company_name
    
    # Get the summary div
    summary_div = about_section.find('div', id='ipoSummary')
    
    if not summary_div:
        print("Warning: IPO Summary div not found")
        return company_data
    
    # Extract all paragraph text
    paragraphs = summary_div.find_all('p')
    description_parts = []
    
    for p in paragraphs:
        text = p.get_text(strip=True)
        # Skip if it's the competitive strength header
        if text == 'Competitive Strength:':
            break
        description_parts.append(text)
    
    # Join and clean the description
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


# we have to use this code for scrping the abut data.

data ecpeted from the this code :
    },
    "about_company": {
      "company_name": "Accretion Nutraveda Ltd.",
      "description": "Incorporated in 2021, Accretion Nutraveda is engaged in themanufacturing of Ayurvedic and Nutraceutical productsin various dosage forms, includingtablets, capsules, oral liquids, powders, oils, and external preparationslike balms, creams, and gels. The company operates as aContract Development and Manufacturing Organization (CDMO), serving both domestic and international markets such as Sri Lanka, Singapore, and the USA. Its products combine classical Ayurvedic principles with modern nutraceutical science to address areas like liver care, women’s health, bone and joint health, cognitive support, and respiratory wellness. Business verticals: It has amanufacturing facility in Gujaratcovers about 10,763 sq. ft., equipped with modern infrastructure, including 13 air handling units, separate processing areas, and quality control systems. The facility is GMP, WHO-GMP, FSSC 22000, ISO 9001:2015, ISO 45001:2018, and Halal certified, with an FSSAI license. Competitive Strengths",
      "competitive_strengths": [
        "Experienced promoters and management Team",
        "Diverse product portfolio",
        "Commitment to quality standards",
        "Relationships with clients and suppliers",
        "Established business process and management framework"
      ],
      "incorporated_year": 2021
    }

but we have to formate this data into the finel data file like :

"about_company": {
      "company_name": "KRM Ayurveda Ltd.",
      "description": "Incorporated on 3 September 2019, KRM Ayurveda Ltd. is operating a network of hospitals and clinics across multiple cities in India as well as marked its presence in abroad through telemedicines consulting and sales. They manufacture Ayurvedic products, herbal and botanical remedies, medicines, supplements and possibly skin care / wellness related items. Presently, the company runs 6 (Six) Hospitals and 5 (Five) Clinics at different locations in the country. Hospitals and Clinics are equipped with the following infrastructure & facilities: Services: As on December 31, 2025, the company have total of 443 employees operating under various departments. Competitive Strengths:"
    },
"competitive_strengths": [
    "IT & Telecom Infra Solutions: Data Center IT Infrastructure, Server & Internet Protocol, Videowall Display Solutions, Powers Solutions, Active Networking, etc.",
    "Auto-Tech Solutions for Defence: Repairs and refurbishments, Reverse Engineering, Control Panel, etc.",
    "Smart Solutions"
],


9. company_financials this info r w'll get from the file "scraper_details_data.py" this file have code of ther module for the data fuinicial so form here we can get the data for the this fnnical info as well.


module code : 
            # Financials
            data['company_financials'] = {'amount_unit': '', 'data': []}
            financials_section = find_header(r'Company\s*Financials')
            if financials_section:
                parent = financials_section.find_parent()
                table = parent.find('table', id='financialTable') if parent else None
                if table:
                    tfoot = table.find('tfoot')
                    if tfoot:
                        data['company_financials']['amount_unit'] = clean_text(tfoot.get_text())
                    table_data = extract_table_data(table)
                    data['company_financials']['data'] = [r for r in table_data if any(v for k,v in r.items() if k!='Period Ended' and v)]



"company_financials": {
      "amount_unit": "Amount in ₹ Crore",
      "data": [
        {
          "Period Ended": "Assets",
          "31 Mar 2025": "53.94",
          "31 Mar 2024": "48.37"
        },
        {
          "Period Ended": "Total Income",
          "31 Mar 2025": "85.63",
          "31 Mar 2024": "60.83"
        },
        {
          "Period Ended": "Profit After Tax",
          "31 Mar 2025": "6.29",
          "31 Mar 2024": "3.14"
        },
        {
          "Period Ended": "EBITDA",
          "31 Mar 2025": "10.77",
          "31 Mar 2024": "6.15"
        },
        {
          "Period Ended": "NET Worth",
          "31 Mar 2025": "15.37",
          "31 Mar 2024": "8.45"
        },
        {
          "Period Ended": "Reserves and Surplus",
          "31 Mar 2025": "9.14",
          "31 Mar 2024": "7.58"
        },
        {
          "Period Ended": "Total Borrowing",
          "31 Mar 2025": "21.37",
          "31 Mar 2024": "19.64"
        }
      ]
    },


we have to save into the formated output as well same like as well .


10. ipo objectivs this data we will get from the file "ipo_table_data_object_timetable_tabs_url.py" this file have code for the obnjects bellow the code is the like 

module code :
def parse_objectives(soup):
    """
    Extract IPO objectives from live page - section with "IPO Objects of the Issue" title
    """
    objectives = []
    
    # Find the objectives section by h2 title
    h2_tags = soup.find_all('h2', class_='section-title')
    
    for h2 in h2_tags:
        section_text = clean_text(h2.get_text())
        
        if "Object" in section_text and "Issue" in section_text:
            # Find parent
            parent = h2.find_parent('div', class_='row')
            if not parent:
                continue
            
            # Find the table with objectives
            table = parent.find('table', class_='table')
            if not table:
                continue
            
            # Get tbody
            tbody = table.find('tbody')
            if not tbody:
                # Try getting rows directly from table
                rows = table.find_all('tr')
            else:
                rows = tbody.find_all('tr')
            
            # Skip header row if it exists
            for idx, row in enumerate(rows):
                cells = row.find_all('td')
                
                # Skip if this looks like a header row
                if not cells or len(cells) < 2:
                    continue
                
                # Check if first cell is a number (serial number)
                first_cell_text = clean_text(cells[0].get_text())
                if first_cell_text.isdigit():
                    # Format: [Serial, Description, Amount]
                    if len(cells) >= 3:
                        obj_id = int(first_cell_text)
                        description = clean_text(cells[1].get_text())
                        amount_text = clean_text(cells[2].get_text())
                    elif len(cells) == 2:
                        # Format: [Serial, Description] - no amount column
                        obj_id = int(first_cell_text)
                        description = clean_text(cells[1].get_text())
                        amount_text = ""
                    else:
                        continue
                else:
                    # First cell is description, no serial number
                    if len(cells) >= 2:
                        obj_id = len(objectives) + 1
                        description = clean_text(cells[0].get_text())
                        amount_text = clean_text(cells[1].get_text())
                    else:
                        continue
                
                # Try to extract numeric amount
                amount = None
                if amount_text and amount_text != '-':
                    try:
                        # Remove currency symbols and commas
                        clean_amount = amount_text.replace('₹', '').replace(',', '').strip()
                        amount = float(clean_amount)
                    except:
                        pass
                
                objectives.append({
                    "id": obj_id,
                    "description": description,
                    "estimated_amount_cr": amount
                })
            
            break
    
    return {"IPO_Objects": objectives}





data expeted and after formted is bioth same as well :

 "IPO_Objects": [
      {
        "id": 1,
        "description": "Purchase of Machineries for Automation in existing Manufacturing unit",
        "estimated_amount_cr": 4.22
      },
      {
        "id": 2,
        "description": "Purchase of Machineries for New Manufacturing Setup",
        "estimated_amount_cr": 8.03
      },
      {
        "id": 3,
        "description": "Funding working capital requirements of our company",
        "estimated_amount_cr": 5.5
      },
      {
        "id": 4,
        "description": "General corporate purposes",
        "estimated_amount_cr": 3.69
      }
    ],




11. key perfomance indicatore as well this data we have to gte from the file "scraper_details_data.py" this file have code of ther module for the data so form here we can get the data for the this KPI info as well.

module code :
# KPI
data['key_performance_indicators'] = []
kpi_section = find_header(r'Key\s*Performance')
if kpi_section:
    parent_row = kpi_section.find_parent('div', class_='row')
    if parent_row:
        for table in parent_row.find_all('table'):
            data['key_performance_indicators'].extend(extract_table_data(table))
            


data like for the same both for the fometed and from the code is both same like :

 "key_performance_indicators": {
        "ROE": {
            "Mar 31, 2025": "52.77%"
        },
        "ROCE": {
            "Mar 31, 2025": "26.88%"
        },
        "Debt/Equity": {
            "Mar 31, 2025": "1.39"
        },
        "RoNW": {
            "Mar 31, 2025": "52.77%"
        },
        "PAT Margin": {
            "Mar 31, 2025": "7.37%"
        },
        "EBITDA Margin": {
            "Mar 31, 2025": "12.63%"
        },
        "Price to Book Value": {
            "Mar 31, 2025": "4.79"
        },
        "EPS Rs.": {
            "Pre IPO": "10.09",
            "Post IPO": "7.36"
        },
        "P/E (x)": {
            "Pre IPO": "11.6",
            "Post IPO": "15.89"
        },
        "Promoter Holding": {
            "Pre IPO": "79.71%",
            "Post IPO": ""
        },
        "Market Cap": {
            "Pre IPO": "₹99.88 Cr.",
            "Post IPO": ""
        }
    },



12. ipo_registrar , contact_details, ipo_lead_managers,  this data we get from the file ""scraper_details_data.py" this file have code:


module code :
# Registrar
    data['ipo_registrar'] = {}
    registrar_section = find_header(r'IPO\s*Registrar')
    if registrar_section:
            parent_card = registrar_section.find_parent('div', class_='card')
            if parent_card:
                name_link = parent_card.find('a', class_='registrar-name')
                if not name_link:
                    p = registrar_section.find_next('p')
                    if p: name_link = p.find('a')
                if name_link: data['ipo_registrar']['name'] = clean_text(name_link.get_text())
                
                ul = parent_card.find('ul', class_='registrar-info')
                if ul:
                    for cls, key in [('fa-phone', 'phone'), ('fa-envelope', 'email')]:
                        icon = ul.find('i', class_=cls)
                        if icon: data['ipo_registrar'][key] = clean_text(icon.find_next_sibling(string=True) or icon.find_next_sibling().get_text())
                    web = ul.find('a', class_='registrar-website')
                    if web: data['ipo_registrar']['website'] = web.get('href', '')

    # Lead Managers
    data['ipo_lead_managers'] = []
    lead_section = find_header(r'Lead\s*Manager')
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

    # Contact
    data['contact_details'] = {}
    contact_section = find_header(r'Contact\s*Details')
    if contact_section:
        parent_card = contact_section.find_parent('div', class_='card')
        if parent_card:
            strong = parent_card.find('strong')
            if strong: data['contact_details']['company_name'] = clean_text(strong.get_text()).replace(' Address', '')
            
            address_parts = []
            start_elem = strong if strong else contact_section
            for elem in start_elem.find_next_siblings('div'):
                if 'registrar-info' in elem.get('class', []) or elem.find('ul'): break
                text = clean_text(elem.get_text())
                if text and 'Contact Details' not in text: address_parts.append(text)
            data['contact_details']['address'] = ', '.join(address_parts[:4])
            
            ul = parent_card.find('ul', class_='registrar-info')
            if ul:
                for cls, key in [('fa-phone', 'phone'), ('fa-envelope', 'email')]:
                        icon = ul.find('i', class_=cls)
                        if icon: data['contact_details'][key] = clean_text(icon.find_next_sibling(string=True) or icon.find_next_sibling().get_text())
                web = ul.find('a', class_='registrar-website')
                if web: data['contact_details']['website'] = web.get('href', '')



use this code for the scraping logic a thiose three of the cmosule data . 


output into the current code and also for the fafter formeted as wlel ;

"ipo_registrar": {
      "name": "Skyline Financial Services Pvt.Ltd.",
      "phone": "02228511022",
      "email": "ipo@skylinerta.com",
      "website": "https://www.skylinerta.com/ipo.php"
    },
    "ipo_lead_managers": [
      "NEXGEN Financial Solutions Pvt. Ltd."
    ],
    "contact_details": {
      "company_name": "Marushika Technology Ltd.",
      "address": "",
      "phone": "0120-4290383",
      "email": "Info@marushika.in",
      "website": "https://www.marushika.in/"
    },


so we have to save this as well.



13.  those all the bellow data we get from the file ""scraper_details_data.py" this file have code so from here we can uyse this code for teh this module to logic scraper is bellow :

module code :

# --- 2. Subscription Page Scraping ---
try:
    # print(f"Fetching subscription page: {subscription_url}")
    r_sub = requests.get(subscription_url, headers=headers, timeout=30)
    if r_sub.status_code == 200:
        soup_sub = BeautifulSoup(r_sub.content, 'html.parser')
        
        tables = soup_sub.find_all('table')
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

except Exception as e:
    print(f"Error scraping subscription page: {e}")

return data






from file data we get like :

"ipo_shares_offered": [
      {
        "Investor Category": "Market Maker Shares Offered",
        "Shares Offered": "5,74,000 (10.00%)"
      },
      {
        "Investor Category": "QIB Shares Offered",
        "Shares Offered": "25,74,000 (44.84%)"
      },
      {
        "Investor Category": "− Anchor Investor Shares Offered",
        "Shares Offered": "15,42,000 (26.86%)"
      },
      {
        "Investor Category": "− QIB (Ex. Anchor) Shares Offered",
        "Shares Offered": "10,32,000 (17.98%)"
      },
      {
        "Investor Category": "NII (HNI) Shares Offered",
        "Shares Offered": "7,80,000 (13.59%)"
      },
      {
        "Investor Category": "− bNII > ₹10L",
        "Shares Offered": "5,19,000 (9.04%)"
      },
      {
        "Investor Category": "− sNII < ₹10L",
        "Shares Offered": "2,61,000 (4.55%)"
      },
      {
        "Investor Category": "Retail Shares Offered",
        "Shares Offered": "18,12,000 (31.57%)"
      },
      {
        "Investor Category": "Total Shares Offered",
        "Shares Offered": "57,40,000 (100.00%)"
      }
    ],
    "subscription_summary_category_wise": [
      {
        "Investor Category": "Qualified Institutional",
        "Subscription (times)": "63.31"
      },
      {
        "Investor Category": "Non Institutional",
        "Subscription (times)": "135.37"
      },
      {
        "Investor Category": "Retail Individual",
        "Subscription (times)": "54.21"
      },
      {
        "Investor Category": "Total Subscription",
        "Subscription (times)": "74.27"
      }
    ],
    "anchor_investors": {
      "total_raise_crore": 20.82,
      "anchor_bid_date": "2026-01-20",
      "shares_offered": 1542000,
      "anchor_portion_cr": 20.82,
      "lock_in_period": {
        "50_percent_end_date_30_days": "2026-02-21",
        "remaining_90_days_end_date": "2026-04-22"
      },
      "anchor_investors_letter_pdf": "https://www.chittorgarh.net/reports/anchor-investor/krm-ayurveda-anchor-investor-list.pdf",
      "anchor_investors_list_link": null
    },



after formated data :


"ipo_shares_offered": [
      {
        "Investor Category": "Market Maker Shares Offered",
        "Shares Offered": "5,74,000 (10.00%)"
      },
      {
        "Investor Category": "QIB Shares Offered",
        "Shares Offered": "25,74,000 (44.84%)"
      },
      {
        "Investor Category": "− Anchor Investor Shares Offered",
        "Shares Offered": "15,42,000 (26.86%)"
      },
      {
        "Investor Category": "− QIB (Ex. Anchor) Shares Offered",
        "Shares Offered": "10,32,000 (17.98%)"
      },
      {
        "Investor Category": "NII (HNI) Shares Offered",
        "Shares Offered": "7,80,000 (13.59%)"
      },
      {
        "Investor Category": "− bNII > ₹10L",
        "Shares Offered": "5,19,000 (9.04%)"
      },
      {
        "Investor Category": "− sNII < ₹10L",
        "Shares Offered": "2,61,000 (4.55%)"
      },
      {
        "Investor Category": "Retail Shares Offered",
        "Shares Offered": "18,12,000 (31.57%)"
      },
      {
        "Investor Category": "Total Shares Offered",
        "Shares Offered": "57,40,000 (100.00%)"
      }
    ],
    "subscription_summary_category_wise": [
      {
        "Investor Category": "Qualified Institutional",
        "Subscription (times)": "63.31"
      },
      {
        "Investor Category": "Non Institutional",
        "Subscription (times)": "135.37"
      },
      {
        "Investor Category": "Retail Individual",
        "Subscription (times)": "54.21"
      },
      {
        "Investor Category": "Total Subscription",
        "Subscription (times)": "74.27"
      }
    ],
    "anchor_investors": {
      "total_raise_crore": 20.82,
      "anchor_bid_date": "2026-01-20",
      "shares_offered": 1542000,
      "anchor_portion_cr": 20.82,
      "lock_in_period": {
        "50_percent_end_date_30_days": "2026-02-21",
        "remaining_90_days_end_date": "2026-04-22"
      },
      "anchor_investors_letter_pdf": "https://www.chittorgarh.net/reports/anchor-investor/krm-ayurveda-anchor-investor-list.pdf",
      "anchor_investors_list_link": null
    },


    
14. subscription_data this data code we can get from the file name "ipo_subscription_live_data.py" so frm here  we have a module for the subscription code :

module code :
def scrape_subscription_table(soup):
    """
    Extract subscription data from the main table
    Returns category-wise subscription and shares details
    """
    subscription_status = {}
    shares_details = {}
    
    # Find the table with subscription data
    tables = soup.find_all('table', class_='table')
    if not tables:
        print("Warning: Subscription table not found")
        return subscription_status, shares_details
    
    main_table = tables[0]  # First table is the subscription table
    rows = main_table.find('tbody').find_all('tr')
    
    category_mapping = {
        'anchor': 'anchor',
        'qib (ex anchor)': 'QIB_ex_anchor',
        'individual investors': 'individual_investors',
        'total': 'total'
    }
    
    for row in rows:
        cells = row.find_all('td')
        if len(cells) < 6:
            continue
        
        # Extract category name
        category_text = clean_text(cells[0].get_text()).lower()
        
        # Determine category key - use more specific matching
        category_key = None
        
        # Check for exact matches first
        if 'qib (ex anchor)' in category_text or 'qib (ex-anchor)' in category_text:
            category_key = 'QIB_ex_anchor'
        elif 'bnii' in category_text or ('nii' in category_text and '>&#8377;10l' in cells[0].decode_contents().lower()) or ('nii' in category_text and '>₹10l' in category_text):
            category_key = 'NII_big'
        elif 'snii' in category_text or ('nii' in category_text and '<&#8377;10l' in cells[0].decode_contents().lower()) or ('nii' in category_text and '<₹10l' in category_text):
            category_key = 'NII_small'
        elif 'nii' in category_text and 'individual' not in category_text and 'bnii' not in category_text and 'snii' not in category_text:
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


def scrape_day_wise_subscription(soup):
    """
    Extract day-wise subscription details from the second table
    Returns list of day-wise subscription data
    """
    day_wise_data = []
    
    tables = soup.find_all('table', class_='table')
    if len(tables) < 2:
        print("Warning: Day-wise subscription table not found")
        return day_wise_data
    
    day_table = tables[1]  # Second table is the day-wise table
    rows = day_table.find('tbody').find_all('tr')
    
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


def extract_notes(soup):
    """Extract notes/disclaimers from the page"""
    notes = []
    
    # Find the notes section
    note_list = soup.find('ul', style=re.compile(r'list-style-type:\s*none'))
    if note_list:
        for li in note_list.find_all('li'):
            note_text = clean_text(li.get_text())
            # Remove the leading asterisk markers
            note_text = re.sub(r'^\*+\s*:\s*', '', note_text)
            if note_text:
                notes.append(note_text)
    
    return notes


def extract_image_info(soup):
    """Extract subscription image information"""
    img_tag = soup.find('img', id='shareImageTag')
    if img_tag:
        return {
            'src': img_tag.get('src', ''),
            'title': img_tag.get('title', '')
        }
    return None


def scrape_subscription_from_url(url, session, company_name=None):
    """
    Fetch and parse subscription data from a live URL
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
        
        response = session.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'lxml')
        
        # Extract company name from h2 if not provided
        if not company_name:
            h2 = soup.find('h2', itemprop='about')
            if h2:
                # Remove "IPO Subscription Status Live" suffix
                company_name = clean_text(h2.get_text()).replace('IPO Subscription Status Live', '').strip()
        
        # Parse subscription summary text
        summary_p = soup.find('p')
        subscription_info = parse_subscription_text(summary_p.get_text() if summary_p else '')
        
        # Extract subscription table data
        subscription_status, shares_details = scrape_subscription_table(soup)
        
        # Extract day-wise subscription
        day_wise_data = scrape_day_wise_subscription(soup)
        
        # Extract notes
        notes = extract_notes(soup)
        
        # Extract image info
        image_info = extract_image_info(soup)
        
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
        
    except requests.RequestException as e:
        print(f"  ✗ Error fetching URL: {e}")
        return None
    except Exception as e:
        print(f"  ✗ Error parsing data: {e}")
        return None





after formted data we have to save like in finel formte is the like this as well.
data like : 

"subscription_data": {
      "name": "KRM Ayurveda Ltd. IPO",
      "subscription_text": "KRM Ayurveda IPO subscribed 74.27 times. The public issue subscribed 54.21 times in the individual investors category, 63.31 times in QIB (Ex Anchor), and 135.37 times in the NII category by January 23, 2026 6:19:21 PM (Day 3).",
      "subscription_status": {
        "overall": 74.27,
        "categories": {
          "anchor": 1,
          "QIB_ex_anchor": 63.31,
          "NII": 135.37,
          "NII_big": 166.53,
          "NII_small": 73.04,
          "individual_investors": 54.21
        }
      },
      "subscription_status_latest": {
        "anchor": {
          "shares_offered": 1542000,
          "shares_bid": 1542000,
          "total_amount_cr": 20.82,
          "applications": null
        },
        "QIB_ex_anchor": {
          "shares_offered": 1032000,
          "shares_bid": 65338000,
          "total_amount_cr": 882.06,
          "applications": 58
        },
        "NII": {
          "shares_offered": 780000,
          "shares_bid": 105585000,
          "total_amount_cr": 1425.4,
          "applications": 16637
        },
        "NII_big": {
          "shares_offered": 520000,
          "shares_bid": 86595000,
          "total_amount_cr": 1169.03,
          "applications": null
        },
        "NII_small": {
          "shares_offered": 260000,
          "shares_bid": 18990000,
          "total_amount_cr": 256.36,
          "applications": null
        },
        "individual_investors": {
          "shares_offered": 1812000,
          "shares_bid": 98222000,
          "total_amount_cr": 1326.0,
          "applications": 49111
        },
        "total": {
          "shares_offered": 3624000,
          "shares_bid": 269145000,
          "total_amount_cr": 3633.46,
          "applications": 65806
        }
      },
      "day_wise_subscription": [
        {
          "date": "Jan 21",
          "day": 1,
          "QIB_ex_anchor": 0.0,
          "NII": 1.7,
          "NII_big": 1.96,
          "NII_small": 1.17,
          "individual_investors": 1.71,
          "total": 1.22
        },
        {
          "date": "Jan 22",
          "day": 2,
          "QIB_ex_anchor": 0.0,
          "NII": 4.44,
          "NII_big": 5.15,
          "NII_small": 3.03,
          "individual_investors": 3.68,
          "total": 2.8
        },
        {
          "date": "Jan 23",
          "day": 3,
          "QIB_ex_anchor": 63.31,
          "NII": 135.37,
          "NII_big": 166.53,
          "NII_small": 73.04,
          "individual_investors": 54.21,
          "total": 74.27
        }
      ],
      "notes": [
        "\"Shares Offered\" and \"Total Amount\" are calculated based on the upper price of the issue price range.",
        "The portion of anchor investors (or market makers) is not included in the total number of shares offered.",
        "Market Maker portion is not included to NII/HNI."
      ],
      "subscription_data_image": {
        "src": "https://www.chittorgarh.net/documents/subscription-image/2620.jpg?abc=c9v",
        "title": "KRM Ayurveda IPO subscription details"
      }
    },


  

15. news data i this data we gte from the ipo_news_data.py so from this file we have  a code for the gte the ipo_news_data likr bellow data we hvae to past as well same it is .


module code :


def parse_news_data(ipo_id, company_name, json_data):
    """Parse and normalize news data from JSON response"""
    news_items = []
    
    if not json_data or json_data.get('msg') != 1:
        return news_items
    
    # Parse ipoAlertsList (contains news)
    alerts_list = json_data.get('ipoAlertsList', [])
    
    for alert in alerts_list:
        news_item = {
            'ipo_id': ipo_id,
            'company_name': company_name,
            'news_id': alert.get('id', ''),
            'news_title': clean_html(alert.get('title', '')),
            'news_date': alert.get('date_posted', ''),
            'news_description': clean_html(alert.get('alert_description', '')),
            'source': 'Chittorgarh IPO Alerts',
            'source_url': f'https://www.chittorgarh.com/ipo/{company_name.lower().replace(" ", "-").replace(".", "")}/news/'
        }
        news_items.append(news_item)
    
    # Also check newList if it contains any items
    new_list = json_data.get('newList', [])
    for news in new_list:
        news_item = {
            'ipo_id': ipo_id,
            'company_name': company_name,
            'news_id': news.get('id', ''),
            'news_title': clean_html(news.get('title', '')),
            'news_date': news.get('date_posted', ''),
            'news_description': clean_html(news.get('description', '')),
            'source': 'Chittorgarh News',
            'source_url': news.get('url', '')
        }
        news_items.append(news_item)
    
    return news_items




after formed as well into the code fom the get th edata we gte t edata like :

"ipo_news": [
            {
                "news_id": 14219,
                "news_title": "KRM Ayurveda IPO Allotment Status",
                "news_date": "Saturday, January 24, 2026 12:15:02 AM",
                "news_description": "The allotment status of KRM Ayurveda Ltd. IPO is now available online. The public issue of KRM Ayurveda IPO was open on Jan 21, 2026 and closed for subscription on Jan 23, 2026. The equity shares of the company to be list at NSE SME .",
                "source": "Chittorgarh IPO Alerts",
                "source_url": "https://www.chittorgarh.com/ipo/krm-ayurveda-ltd-ipo/news/"
            },
            {
                "news_id": "",
                "news_title": "Krm Ayurveda share price",
                "news_date": "",
                "news_description": "Track Krm Ayurveda share price today on NSE/BSE with real-time updates. Check stock performance, fundamentals, market cap, shareholding, financial reports, annual & quarterly results, and profit & ...",
                "source": "Chittorgarh News",
                "source_url": ""
            },
            {
                "news_id": "",
                "news_title": "NSE SME KRM Ayurveda rings the opening bell like a healing conch",
                "news_date": "",
                "news_description": "KRM Ayurveda's IPO was subscribed 46.98 times. The issue opened for bidding on 21 January 2026 and it closed on 23 January 2026. The price band of the IPO was fixed between Rs 128 to Rs 135 per equity ...",
                "source": "Chittorgarh News",
                "source_url": ""
            },
            {
                "news_id": "",
                "news_title": "KRM Ayurveda IPO: Shares pop 28% on debut, huge investor buzz",
                "news_date": "",
                "news_description": "KRM Ayurveda's shares opened at a 28% premium on their market debut, surpassing IPO price expectations. The company's strong listing performance beat market predictions.",
                "source": "Chittorgarh News",
                "source_url": ""
            },
    ],
  



and last of the we can ad dth mets data whre the basic nf like scrape at and more data as well .



so basicaly the file "formated_sample_json_output.json"  this file is the finel output file is the we forted after data file .


we have to all the carper file module here for the data scrape and also use the all module a slwel same logic but int te our project stucure .

we can use this code as well.

so plese make sure this code use this code as wlel we have to make sure use those code and do theoutput into theonce single fuile not in multipuls files so plese use those all code and formate code uluties crete forthe formate data as well.

scrap data  -> ckean thise data -> formate the data acoording to use -> and then save the darta in truewsitch json mongo, sql if switch true as wlel . 


so plese check those all things and make sure this all ciode use we or not into the out project samn amke perfect .