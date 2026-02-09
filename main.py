"""
Chittorgarh IPO Scraper - Main Entry Point
A professional web scraper for IPO data from Chittorgarh.com

Usage:
    python main.py                          # Run full scraping pipeline
    python main.py --mode list              # Fetch IPO list only
    python main.py --mode details           # Fetch IPO details only
    python main.py --mode subscription      # Fetch subscription data only
    python main.py --mode news              # Fetch IPO news only
    python main.py --mode cron              # Run as scheduled cron job
    python main.py --limit 5                # Limit to first N IPOs
    python main.py --dry-run                # Show what would be done without executing
"""

import sys
import argparse
from datetime import datetime
from typing import List, Dict, Any

# Add project root to path
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from config import get_config
from utils.logger import get_logger, log_header, log_progress
from utils.session_manager import save_session
from scraper import (
    IPOListFetcher, 
    IPODetailFetcher, 
    AnchorInvestorScraper,
    SubscriptionScraper,
    IPONewsFetcher
)
from services.json_writer import save_to_json, load_from_json
from services.cron_runner import CronRunner
from db import save_to_mongo, save_to_sql

logger = get_logger('main')


def fetch_ipo_list(download_logos: bool = True) -> List[Dict[str, Any]]:
    """
    Fetch IPO list from Chittorgarh API
    
    Args:
        download_logos: Whether to download logos
        
    Returns:
        List of IPO records
    """
    log_header("STEP 1: Fetching IPO List")
    
    fetcher = IPOListFetcher()
    
    # Fetch new data
    new_data = fetcher.fetch_ipo_list()
    
    if not new_data:
        logger.warning("No IPO data fetched")
        return []
    
    # Load existing data
    existing_data = load_from_json('ipo_data')
    
    # Merge data
    merged_data, new_count = fetcher.merge_with_existing(new_data, existing_data)
    
    logger.info(f"Existing: {len(existing_data)}, New: {new_count}, Total: {len(merged_data)}")
    
    # Download logos if enabled
    if download_logos:
        merged_data = fetcher.download_logos(merged_data)
    
    # Save to JSON
    save_to_json(merged_data, 'ipo_data')
    save_to_json(merged_data, 'ipo_data', timestamped=True)
    
    return merged_data


def build_unified_record(
    ipo: Dict[str, Any],
    details: Dict[str, Any],
    anchor_data: Dict[str, Any],
    subscription_data: Dict[str, Any],
    news_data: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Build a single unified record for one IPO matching the expected output format.
    
    Args:
        ipo: Base IPO record from API list
        details: Details from IPODetailFetcher (tabs, intro, IPO_Details_table, 
                 timetable, reservation, lot_size, financials, objectives, kpi,
                 registrar, lead_managers, contact, shares_offered)
        anchor_data: About company + anchor investor data
        subscription_data: Subscription scraper output (or None)
        news_data: List of news items
        
    Returns:
        Single unified record
    """
    record = {}
    
    # === API list fields ===
    record['company_name'] = ipo.get('company_name')
    record['company_url'] = ipo.get('company_url')
    record['ipo_id'] = ipo.get('ipo_id')
    record['api_open_date'] = ipo.get('api_open_date')
    record['api_close_date'] = ipo.get('api_close_date')
    record['api_listing_date'] = ipo.get('api_listing_date')
    record['api_issue_price'] = ipo.get('api_issue_price')
    record['api_issue_amount_cr'] = ipo.get('api_issue_amount_cr')
    record['api_listing_at'] = ipo.get('api_listing_at')
    record['api_lead_manager'] = ipo.get('api_lead_manager')
    record['api_lead_manager_url'] = ipo.get('api_lead_manager_url')
    record['api_logo_url'] = ipo.get('api_logo_url')
    record['local_logo_local_path'] = ipo.get('local_logo_local_path', '')
    record['api_scraped_at'] = ipo.get('api_scraped_at')
    
    # === Tabs ===
    record['tabs_links'] = details.get('tabs_links', {"tabs": []})
    
    # === Company Intro ===
    record['company_intro'] = details.get('company_intro', '')
    
    # === Card data ===
    record['ipo_open'] = details.get('ipo_open', '')
    record['ipo_close'] = details.get('ipo_close', '')
    record['price_band'] = details.get('price_band', '')
    record['market_cap'] = details.get('market_cap', '')
    
    # === IPO Details Table (flattened with _table suffix) ===
    record['IPO_Details_table'] = details.get('IPO_Details_table', {})
    
    # === IPO Timetable ===
    record['ipoTimetable'] = details.get('ipoTimetable', {})
    
    # === IPO Reservation ===
    record['ipo_reservation'] = details.get('ipo_reservation', {})
    
    # === IPO Lot Size ===
    record['ipo_lot_size'] = details.get('ipo_lot_size', {})
    
    # === About Company (description only) ===
    about = anchor_data.get('about_company', {})
    record['about_company'] = {
        'company_name': about.get('company_name', ''),
        'description': about.get('description', '')
    }
    
    # === Competitive Strengths (top level) ===
    record['competitive_strengths'] = about.get('competitive_strengths', [])
    
    # === Company Financials ===
    record['company_financials'] = details.get('company_financials', {'amount_unit': '', 'data': []})
    
    # === IPO Objects ===
    record['IPO_Objects'] = details.get('IPO_Objects', [])
    
    # === Key Performance Indicators ===
    kpi_raw = details.get('key_performance_indicators', [])
    # Convert list of dicts to nested dict format if needed
    if isinstance(kpi_raw, list):
        kpi_dict = {}
        for row in kpi_raw:
            if isinstance(row, dict) and len(row) >= 2:
                keys = list(row.keys())
                metric_name = row.get(keys[0], '') if keys else ''
                if metric_name:
                    values = {k: v for k, v in row.items() if k != keys[0] and v}
                    kpi_dict[metric_name] = values
        record['key_performance_indicators'] = kpi_dict
    else:
        record['key_performance_indicators'] = kpi_raw
    
    # === IPO Registrar ===
    record['ipo_registrar'] = details.get('ipo_registrar', {})
    
    # === IPO Lead Managers ===
    record['ipo_lead_managers'] = details.get('ipo_lead_managers', [])
    
    # === Contact Details ===
    record['contact_details'] = details.get('contact_details', {})
    
    # === IPO Shares Offered ===
    record['ipo_shares_offered'] = details.get('ipo_shares_offered', [])
    
    # === Subscription Summary (from detail page) ===
    record['subscription_summary_category_wise'] = details.get('subscription_summary', [])
    
    # === Anchor Investors ===
    record['anchor_investors'] = anchor_data.get('anchor_investors', {})
    
    # === Anchor Investor Allocation (from detail page) ===
    record['anchor_investor_allocation'] = details.get('anchor_investor_allocation', [])
    
    # === Subscription Data (from live subscription page) ===
    if subscription_data:
        sub = subscription_data
        record['subscription_data'] = {
            'name': sub.get('name', ''),
            'subscription_text': sub.get('subscription_text', ''),
            'subscription_status': sub.get('subscription_status', {}),
            'subscription_status_latest': sub.get('shares_details', {}),
            'day_wise_subscription': sub.get('day_wise_subscription', []),
            'notes': sub.get('notes', []),
            'subscription_data_image': sub.get('image', {})
        }
    else:
        record['subscription_data'] = {}
    
    # === IPO News ===
    record['ipo_news'] = news_data or []
    
    # === Metadata ===
    record['metadata'] = {
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat(),
        'version': '1.0'
    }
    
    return record


def fetch_all_ipo_data(ipo_list: List[Dict], limit: int = None) -> List[Dict[str, Any]]:
    """
    Fetch all data for each IPO in the list — details, anchor, subscription, news.
    Produces a single unified record per IPO.
    
    Args:
        ipo_list: List of IPO records from API
        limit: Maximum number of IPOs to process
        
    Returns:
        List of unified IPO records
    """
    log_header("STEP 2: Fetching Complete IPO Data (Details + Subscription + News)")
    
    if limit:
        ipo_list = ipo_list[:limit]
    
    detail_fetcher = IPODetailFetcher()
    anchor_scraper = AnchorInvestorScraper()
    subscription_scraper = SubscriptionScraper()
    news_fetcher = IPONewsFetcher()
    
    results = []
    total = len(ipo_list)
    
    for idx, ipo in enumerate(ipo_list, 1):
        company_name = ipo.get('company_name', 'Unknown')
        company_url = ipo.get('company_url')
        ipo_id = ipo.get('ipo_id')
        
        log_progress(idx, total, 'IPOs')
        logger.info(f"Processing: {company_name}")
        
        if not company_url:
            logger.warning(f"  No URL for {company_name}")
            results.append(ipo)
            continue
        
        # --- 2a. Main page details (tabs, intro, IPO_Details_table, timetable, reservation,
        #         lot_size, financials, objectives, kpi, registrar, lead_managers, contact,
        #         shares_offered, subscription_summary) ---
        details = detail_fetcher.fetch_ipo_details(company_url)
        
        if details.get('scraped_success'):
            logger.info(f"  ✓ Details scraped")
        else:
            logger.warning(f"  ✗ Details failed")
        
        # --- 2b. Anchor investors + About company ---
        anchor_data = anchor_scraper.scrape_from_url(company_url)
        logger.info(f"  ✓ Anchor/About scraped")
        
        # --- 2c. Subscription data ---
        subscription_data = None
        if ipo_id:
            subscription_data = subscription_scraper.scrape_subscription(str(ipo_id), company_name)
            if subscription_data:
                logger.info(f"  ✓ Subscription scraped")
            else:
                logger.warning(f"  ⚠ Subscription not available")
        
        # --- 2d. News ---
        news_data = []
        if ipo_id:
            news_data = news_fetcher.fetch_news(ipo_id, company_name)
            logger.info(f"  ✓ News: {len(news_data)} items")
        
        # --- Build unified record ---
        unified = build_unified_record(ipo, details, anchor_data, subscription_data, news_data)
        results.append(unified)
    
    # Save results
    save_to_json(results, 'ipo_complete_data')
    save_to_json(results, 'ipo_complete_data', timestamped=True)
    
    return results


def save_to_databases(data: List[Dict]):
    """
    Save data to configured databases
    
    Args:
        data: Data to save
    """
    log_header("STEP 3: Saving to Databases")
    
    config = get_config()
    
    # Save to MongoDB
    if config.save_to_mongo:
        count = save_to_mongo(data)
        logger.info(f"Saved {count} records to MongoDB")
    else:
        logger.info("MongoDB saving disabled")
    
    # Save to SQL Server
    if config.save_to_sql:
        count = save_to_sql(data)
        logger.info(f"Saved {count} records to SQL Server")
    else:
        logger.info("SQL Server saving disabled")


def run_full_pipeline(limit: int = None, download_logos: bool = True):
    """
    Run the complete scraping pipeline
    
    Args:
        limit: Maximum number of IPOs to process
        download_logos: Whether to download logos
    """
    log_header("CHITTORGARH IPO SCRAPER")
    logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    config = get_config()
    config.ensure_directories()
    
    try:
        # Step 1: Fetch IPO list
        ipo_list = fetch_ipo_list(download_logos=download_logos)
        
        if not ipo_list:
            logger.error("No IPO data available. Exiting.")
            return
        
        # Step 2: Fetch ALL data (details + anchor + subscription + news) per IPO
        complete_data = fetch_all_ipo_data(ipo_list, limit=limit)
        
        # Step 3: Save to databases
        save_to_databases(complete_data)
        
        # Save session
        save_session()
        
        log_header("SCRAPING COMPLETED")
        logger.info(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"Total IPOs processed: {len(complete_data)}")
        
    except KeyboardInterrupt:
        logger.info("\nScraping interrupted by user")
        save_session()
    except Exception as e:
        logger.exception(f"Pipeline failed: {e}")
        raise


def run_cron_mode():
    """Run the scraper in cron mode"""
    log_header("STARTING CRON MODE")
    
    runner = CronRunner(run_full_pipeline)
    runner.run_blocking()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Chittorgarh IPO Scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python main.py                      # Full pipeline
    python main.py --mode list          # Fetch IPO list only
    python main.py --mode details       # Fetch details only
    python main.py --mode news          # Fetch news only
    python main.py --limit 5            # Process first 5 IPOs
    python main.py --mode cron          # Run as scheduled job
        """
    )
    
    parser.add_argument(
        '--mode',
        choices=['full', 'list', 'details', 'news', 'cron'],
        default='full',
        help='Scraping mode (default: full)'
    )
    
    parser.add_argument(
        '--limit',
        type=int,
        default=None,
        help='Maximum number of IPOs to process'
    )
    
    parser.add_argument(
        '--no-logos',
        action='store_true',
        help='Skip logo downloads'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show configuration without running'
    )
    
    parser.add_argument(
        '--config',
        action='store_true',
        help='Print current configuration'
    )
    
    args = parser.parse_args()
    
    config = get_config()
    
    # Print config if requested
    if args.config or args.dry_run:
        config.print_config()
        if args.dry_run:
            return
    
    # Ensure directories exist
    config.ensure_directories()
    
    # Run based on mode
    if args.mode == 'cron':
        run_cron_mode()
    
    elif args.mode == 'list':
        fetch_ipo_list(download_logos=not args.no_logos)
    
    elif args.mode == 'details':
        ipo_list = load_from_json('ipo_data')
        if ipo_list:
            fetch_all_ipo_data(ipo_list, limit=args.limit)
        else:
            logger.error("No IPO list found. Run with --mode list first.")
    
    elif args.mode == 'news':
        ipo_list = load_from_json('ipo_data')
        if ipo_list:
            if args.limit:
                ipo_list = ipo_list[:args.limit]
            news_fetcher = IPONewsFetcher()
            all_news = {}
            for ipo in ipo_list:
                ipo_id = ipo.get('ipo_id')
                company = ipo.get('company_name', 'Unknown')
                if ipo_id:
                    news = news_fetcher.fetch_news(ipo_id, company)
                    all_news[company] = news
                    logger.info(f"  {company}: {len(news)} news items")
            save_to_json(all_news, 'ipo_news_data')
        else:
            logger.error("No IPO list found. Run with --mode list first.")
    
    else:  # full
        run_full_pipeline(limit=args.limit, download_logos=not args.no_logos)


if __name__ == '__main__':
    main()
