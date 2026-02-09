"""Debug script to check HTML structure for parsing"""
from utils.session_manager import get_session_manager
from bs4 import BeautifulSoup

sm = get_session_manager()
r = sm.get('https://www.chittorgarh.com/ipo/brandman-retail-ipo/2274/')
soup = BeautifulSoup(r.content, 'html.parser')

# Check for tabs
flex = soup.find('div', class_='d-flex flex-wrap gap-2')
print('flex container found:', flex is not None)
if flex:
    links = flex.find_all('a')
    print(f'  links count: {len(links)}')
    for a in links[:3]:
        cls = a.get('class', [])
        print(f'    text={a.get_text(strip=True)[:40]}  class={cls}')
else:
    # Search for ipo-tab links anywhere
    ipo_tabs = soup.find_all('a', class_='ipo-tab')
    print(f'  ipo-tab links elsewhere: {len(ipo_tabs)}')
    for a in ipo_tabs[:3]:
        print(f'    text={a.get_text(strip=True)[:40]}  href={a.get("href","")[:60]}')

# Check for IPO Details section
print()
h2s = soup.find_all('h2', class_='section-title')
print(f'section-title h2 count: {len(h2s)}')
for h2 in h2s:
    txt_no_sep = h2.get_text(strip=True)
    txt_sep = ' '.join(h2.get_text(separator=' ').strip().split())
    print(f'  no_sep="{txt_no_sep}"  sep="{txt_sep}"')

# Also check ALL h2 tags
print()
all_h2 = soup.find_all('h2')
print(f'All h2 count: {len(all_h2)}')
for h2 in all_h2:
    txt = h2.get_text(strip=True)[:60]
    cls = h2.get('class', [])
    if txt:
        print(f'  h2: text="{txt}" class={cls}')

# Check for company-ratios div
print()
cr = soup.find('div', class_='company-ratios')
print('company-ratios div found:', cr is not None)
if cr:
    ul = cr.find('ul', class_='top-ratios')
    print(f'  top-ratios ul found: {ul is not None}')
