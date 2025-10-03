"""
Configuration settings for the Zoho Books invoice scraper.
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for scraper settings."""
    
    # URLs
    ZOHO_BOOKS_DEMO_URL = os.getenv('ZOHO_BOOKS_DEMO_URL', 'https://demo.zohobooks.com')
    
    # Browser settings
    HEADLESS = os.getenv('HEADLESS', 'False').lower() == 'true'
    WAIT_TIMEOUT = int(os.getenv('WAIT_TIMEOUT', 30))
    PAGE_LOAD_TIMEOUT = int(os.getenv('PAGE_LOAD_TIMEOUT', 30))
    IMPLICIT_WAIT = int(os.getenv('IMPLICIT_WAIT', 10))
    
    # CSV settings
    OUTPUT_DIR = os.getenv('OUTPUT_DIR', 'output')
    CSV_FILENAME_PREFIX = os.getenv('CSV_FILENAME_PREFIX', 'zoho_invoices')
    
    # Logging settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/scraper.log')
    
    # Target invoice statuses
    TARGET_STATUSES = ['paid', 'partially paid']
    
    # CSV columns
    CSV_COLUMNS = ['invoice_id', 'customer', 'amount', 'paid_at', 'status']