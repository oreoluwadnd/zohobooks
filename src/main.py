#!/usr/bin/env python3
"""
Main entry point for the Zoho Books Invoice Scraper.
Production-grade web scraper for collecting paid invoices using Playwright.
"""
import sys
import time
import traceback
from datetime import datetime
from src.config import Config
from src.logger import setup_logger
from src.browser import PlaywrightBrowserManager
from src.scraper import PlaywrightInvoiceScraper
from src.csv_exporter import CSVExporter

def main():
    """Main function to orchestrate the scraping process."""
    
    # Setup logging
    logger = setup_logger()
    
    # Record start time
    start_time = time.time()
    
    logger.info("="*60)
    logger.info("🚀 ZOHO BOOKS INVOICE SCRAPER STARTED")
    logger.info("="*60)
    logger.info(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Target statuses: {', '.join(Config.TARGET_STATUSES)}")
    logger.info(f"Headless mode: {Config.HEADLESS}")
    
    try:
        # Initialize Playwright browser
        logger.info("🎭 Initializing Playwright browser...")
        browser = PlaywrightBrowserManager()
        if not browser.initialize_driver():
            logger.error("❌ Failed to initialize Playwright browser")
            return False
        
        with browser:
            
            # Step 1: Browser already initialized above
            logger.info("📱 Step 1: Browser initialized successfully")
            
            # Step 2: Navigate to Zoho Books Demo
            logger.info("🌐 Step 2: Navigating to Zoho Books Demo...")
            if not browser.navigate_to_zoho_demo():
                logger.error("❌ Failed to navigate to Zoho Books Demo")
                return False
            
            # Step 3: Navigate to Invoices page
            logger.info("📋 Step 3: Navigating to Sales > Invoices...")
            if not browser.navigate_to_invoices():
                logger.error("❌ Failed to navigate to Invoices page")
                return False
            
            # Step 4: Scrape invoice data
            logger.info("🔍 Step 4: Scraping invoice data...")
            scraper = PlaywrightInvoiceScraper(browser)
            invoices_data = scraper.scrape_invoices()
            
            if not invoices_data:
                logger.warning("⚠️  No matching invoices found")
                return False
            
            # Step 5: Export to CSV
            logger.info("💾 Step 5: Exporting data to CSV...")
            exporter = CSVExporter()
            csv_filepath = exporter.export_invoices(invoices_data)
            
            if not csv_filepath:
                logger.error("❌ Failed to export CSV")
                return False
            
            # Step 6: Validate export
            logger.info("✅ Step 6: Validating export...")
            if not exporter.validate_csv_structure(csv_filepath):
                logger.error("❌ CSV validation failed")
                return False
            
            # Success!
            end_time = time.time()
            execution_time = end_time - start_time
            
            logger.info("="*60)
            logger.info("🎉 SCRAPING COMPLETED SUCCESSFULLY!")
            logger.info("="*60)
            logger.info(f"✅ Invoices scraped: {len(invoices_data)}")
            logger.info(f"📁 CSV file: {csv_filepath}")
            logger.info(f"⏱️  Execution time: {execution_time:.2f} seconds")
            logger.info(f"🏁 End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Display results in table format
            logger.info("\n" + "="*80)
            logger.info("📊 SCRAPED INVOICES SUMMARY")
            logger.info("="*80)
            
            # Table header
            header = f"{'Invoice ID':<15} {'Customer':<25} {'Amount':<15} {'Date':<15} {'Status':<15}"
            logger.info(header)
            logger.info("-"*80)
            
            # Table rows
            for invoice in invoices_data:
                row = f"{invoice['invoice_id']:<15} {invoice['customer'][:24]:<25} {invoice['amount']:<15} {invoice['paid_at']:<15} {invoice['status']:<15}"
                logger.info(row)
            
            logger.info("="*80 + "\n")
            
            # Small delay before closing browser
            logger.info("⏳ Waiting before closing browser...")
            time.sleep(2)
            
            return True
    
    except KeyboardInterrupt:
        logger.info("🛑 Scraping interrupted by user")
        return False
    
    except Exception as e:
        logger.error(f"💥 Unexpected error: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return False
    
    finally:
        end_time = time.time()
        execution_time = end_time - start_time
        logger.info(f"Total execution time: {execution_time:.2f} seconds")

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)