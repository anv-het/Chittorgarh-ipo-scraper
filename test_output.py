"""Quick test to validate the output JSON format"""
import json

with open('data/raw/ipo_complete_data_latest.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

r = data[0]

print("=" * 60)
print("OUTPUT FORMAT VALIDATION")
print("=" * 60)

print(f"\nTotal records: {len(data)}")
print(f"\nAll top-level keys ({len(r.keys())}):")
for k in r.keys():
    v = r[k]
    if isinstance(v, str):
        print(f"  {k}: {v[:80]}..." if len(v) > 80 else f"  {k}: {v}")
    elif isinstance(v, list):
        print(f"  {k}: list[{len(v)}]")
    elif isinstance(v, dict):
        print(f"  {k}: dict{{{', '.join(list(v.keys())[:4])}{'...' if len(v)>4 else ''}}}")
    else:
        print(f"  {k}: {v}")

# Check expected keys from formated_sample_json_output.json
expected_keys = [
    'company_name', 'company_url', 'ipo_id',
    'api_open_date', 'api_close_date', 'api_listing_date',
    'api_issue_price', 'api_issue_amount_cr', 'api_listing_at',
    'api_lead_manager', 'api_lead_manager_url', 'api_logo_url',
    'local_logo_local_path', 'api_scraped_at',
    'tabs_links', 'company_intro',
    'ipo_open', 'ipo_close', 'price_band', 'market_cap',
    'IPO_Details_table', 'ipoTimetable',
    'ipo_reservation', 'ipo_lot_size',
    'about_company', 'competitive_strengths',
    'company_financials', 'IPO_Objects',
    'key_performance_indicators',
    'ipo_registrar', 'ipo_lead_managers', 'contact_details',
    'ipo_shares_offered', 'subscription_summary_category_wise',
    'anchor_investors', 'anchor_investor_allocation',
    'subscription_data', 'ipo_news', 'metadata'
]

print(f"\n{'='*60}")
print("KEY PRESENCE CHECK")
print(f"{'='*60}")

missing = []
for key in expected_keys:
    present = key in r
    status = "✓" if present else "✗ MISSING"
    print(f"  {status}: {key}")
    if not present:
        missing.append(key)

if missing:
    print(f"\nMISSING KEYS: {missing}")
else:
    print(f"\n✓ ALL {len(expected_keys)} EXPECTED KEYS PRESENT!")

# Show subscription_data structure
print(f"\n{'='*60}")
print("SUBSCRIPTION DATA STRUCTURE")
print(f"{'='*60}")
sd = r.get('subscription_data', {})
for k, v in sd.items():
    if isinstance(v, dict):
        print(f"  {k}: dict{{{', '.join(list(v.keys())[:5])}{'...' if len(v)>5 else ''}}}")
    elif isinstance(v, list):
        print(f"  {k}: list[{len(v)}]")
    else:
        print(f"  {k}: {str(v)[:80]}")

# Show KPI structure
print(f"\n{'='*60}")
print("KPI STRUCTURE (should be nested dict, not list)")
print(f"{'='*60}")
kpi = r.get('key_performance_indicators', {})
print(f"  type: {type(kpi).__name__}")
if isinstance(kpi, dict):
    for k, v in list(kpi.items())[:5]:
        print(f"  {k}: {v}")

# Show news
print(f"\n{'='*60}")
print("NEWS")
print(f"{'='*60}")
news = r.get('ipo_news', [])
print(f"  count: {len(news)}")
if news:
    print(f"  first item keys: {list(news[0].keys())}")
    print(f"  first title: {news[0].get('news_title', '')[:60]}")
