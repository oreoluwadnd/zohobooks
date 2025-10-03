"""
Invoice scraper module for extracting invoice data from Zoho Books using Playwright.
"""
import re
import time
from datetime import datetime
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from src.config import Config
from src.logger import setup_logger

class PlaywrightInvoiceScraper:
    """Handles the scraping of invoice data from Zoho Books using Playwright."""
    
    def __init__(self, browser_manager):
        self.browser = browser_manager
        self.page = browser_manager.page
        self.logger = setup_logger()
        self.invoices_data = []
    
    def scrape_invoices(self):
        """Scrape all paid and partially paid invoices."""
        try:
            self.logger.info("Starting invoice scraping...")
            
           
            table = self._wait_for_invoices_table()
            if not table:
                self.logger.error("Could not find invoices table")
                return []
            
          
            invoice_rows = self._get_invoice_rows(table)
            
            if not invoice_rows:
                self.logger.warning("No invoice rows found")
                return []
            
           
            for i, row in enumerate(invoice_rows):
                try:
                    invoice_data = self._extract_invoice_data(row, i + 1)
                    if invoice_data and invoice_data['status'].lower() in Config.TARGET_STATUSES:
                        self.invoices_data.append(invoice_data)
                        self.logger.info(f"Extracted invoice: {invoice_data['invoice_id']} - {invoice_data['status']}")
                    
                except Exception as e:
                    self.logger.warning(f"Failed to extract data from row {i + 1}: {str(e)}")
                    continue
            
            self.logger.info(f"Successfully scraped {len(self.invoices_data)} invoices")
            return self.invoices_data
            
        except Exception as e:
            self.logger.error(f"Error during invoice scraping: {str(e)}")
            return []
    
    def _wait_for_invoices_table(self):
        """Wait for the invoices table to be present using modern Playwright locators."""
        try:
            # Strategy 1: Look for common Zoho Books table patterns
            table_selectors = [
                # Zoho Books specific
                "//*[@id='vertically-scrolled-table']",
               "/html/body/div[2]/div[3]/div[3]/main/div[1]/div[2]/div[2]/div[3]/table",
            ]
            
            timeout = Config.WAIT_TIMEOUT * 1000  # Convert to milliseconds
            
            for selector in table_selectors:
                try:
                    # Use locator (modern API)
                    locator = self.page.locator(selector).first
                    locator.wait_for(state='visible', timeout=timeout)
                    
                    # Get the element handle for compatibility
                    element = locator.element_handle()
                    if element:
                        self.logger.info(f"✅ Found invoices table using selector: {selector}")
                        return element
                        
                except PlaywrightTimeoutError:
                    continue
                except Exception as e:
                    self.logger.debug(f"Selector {selector} failed: {str(e)}")
                    continue
            
            # Last resort: Find any table and validate it has data
            self.logger.warning("Using fallback table detection")
            tables = self.page.locator("table").all()
            
            for i, table_locator in enumerate(tables):
                try:
                    if table_locator.is_visible():
                        # Check if table has rows
                        rows = table_locator.locator("tr").count()
                        if rows > 1:  # Has header + at least one data row
                            self.logger.info(f"Using table #{i+1} with {rows} rows")
                            return table_locator.element_handle()
                except:
                    continue
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error waiting for invoices table: {str(e)}")
            return None
    
    def _get_invoice_rows(self, table):
        """Get all invoice rows from the table using modern locator API."""
        try:
            
            page = self.page
            
            
            tbody_locator = page.locator("tbody tr")
            tbody_count = tbody_locator.count()
            
            if tbody_count > 0:
                self.logger.info(f"✅ Found {tbody_count} rows in tbody")
               
                return [tbody_locator.nth(i) for i in range(tbody_count)]
            
            
            self.logger.info("Trying fallback: all tr elements with td cells")
            all_rows_locator = page.locator("table tr:has(td)")
            rows_count = all_rows_locator.count()
            
            if rows_count > 0:
                self.logger.info(f"✅ Found {rows_count} data rows (excluding headers)")
                return [all_rows_locator.nth(i) for i in range(rows_count)]
            
            self.logger.warning("No rows found with any strategy")
            return []
            
        except Exception as e:
            self.logger.error(f"Error getting invoice rows: {str(e)}")
            return []
    
    def _extract_invoice_data(self, row_locator, row_number):
        """
        Extract invoice data from a table row locator based on Zoho Books structure.
        
        Expected columns (0-indexed):
        0: Checkbox (skip)
        1: Date
        2: Invoice# (with link)
        3: Order Number
        4: CustomerName
        5: Status (span with class)
        6: Due Date
        7: Amount
        8: Balance Due
        9: Actions (skip)
        """
        try:
            # Get all cells in the row using locator
            cells_locator = row_locator.locator("td")
            cells_count = cells_locator.count()
            
            if cells_count < 9:
                return None
            
           
            invoice_data = {
                'invoice_id': '',
                'customer': '',
                'amount': '',
                'paid_at': '',
                'status': ''
            }
            
           
            try:
                date_cell = cells_locator.nth(1)
                invoice_data['paid_at'] = date_cell.inner_text().strip()
            except Exception as e:
                self.logger.debug(f"Row {row_number}: Failed to extract date - {str(e)}")
            
           
            try:
                invoice_cell = cells_locator.nth(2)
                invoice_link = invoice_cell.locator("a[href*='invoice']")
                if invoice_link.count() > 0:
                    invoice_data['invoice_id'] = invoice_link.inner_text().strip()
                else:
                    
                    invoice_data['invoice_id'] = invoice_cell.inner_text().strip()
            except Exception as e:
                self.logger.debug(f"Row {row_number}: Failed to extract invoice ID - {str(e)}")
            
            
            try:
                customer_cell = cells_locator.nth(4)
              
                customer_title = customer_cell.get_attribute("title")
                if customer_title:
                    invoice_data['customer'] = customer_title.strip()
                else:
                    
                    customer_text = customer_cell.inner_text().strip()
                    
                    invoice_data['customer'] = customer_text.split('\n')[0].strip()
            except Exception as e:
                self.logger.debug(f"Row {row_number}: Failed to extract customer - {str(e)}")
            

            try:
                status_cell = cells_locator.nth(5)
                status_span = status_cell.locator("span.list-status-column")
                if status_span.count() > 0:
                    invoice_data['status'] = status_span.inner_text().strip()
                else:
                   
                    invoice_data['status'] = status_cell.inner_text().strip()
            except Exception as e:
                self.logger.debug(f"Row {row_number}: Failed to extract status - {str(e)}")
            
       
            try:
                amount_cell = cells_locator.nth(7)
                amount_text = amount_cell.inner_text().strip()
                invoice_data['amount'] = amount_text
            except Exception as e:
                self.logger.debug(f"Row {row_number}: Failed to extract amount - {str(e)}")
            
            
            invoice_data = {k: v.strip() if isinstance(v, str) else v for k, v in invoice_data.items()}
            
            
            if not invoice_data['invoice_id'] or not invoice_data['status']:
                return None
            
            
            return invoice_data
            
        except Exception as e:
            self.logger.error(f"Error extracting data from row {row_number}: {str(e)}")
            return None
    
    def get_page_html(self):
        """Get the current page HTML for debugging."""
        try:
            return self.page.content()
        except Exception as e:
            self.logger.error(f"Error getting page HTML: {str(e)}")
            return ""
    
    def take_screenshot(self, filename="debug_screenshot.png"):
        """Take a screenshot for debugging."""
        try:
            self.page.screenshot(path=filename, full_page=True)
            self.logger.info(f"Screenshot saved to {filename}")
            return True
        except Exception as e:
            self.logger.error(f"Error taking screenshot: {str(e)}")
            return False
