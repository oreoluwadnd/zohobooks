"""
Browser automation module using Playwright.
"""
import time
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext, TimeoutError as PlaywrightTimeoutError
from src.config import Config
from src.logger import setup_logger

class PlaywrightBrowserManager:
    """Manages browser automation using Playwright."""
    
    def __init__(self):
        self.playwright = None
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.page: Page = None
        self.logger = setup_logger()
        
    def initialize_driver(self):
        """Initialize Playwright browser."""
        try:
            self.logger.info("Initializing Playwright browser...")
            
            # Start Playwright
            self.playwright = sync_playwright().start()
            
            # Launch browser - Chromium with stealth settings
            self.browser = self.playwright.chromium.launch(
                headless=Config.HEADLESS,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-security',
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-setuid-sandbox',
                ],
                slow_mo=100 if not Config.HEADLESS else 0,  # Slow down for visibility in headed mode
            )
            
            # Create context with realistic viewport and user agent
            self.context = self.browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/New_York',
                permissions=['geolocation'],
                java_script_enabled=True,
            )
            
            # Add stealth scripts to bypass detection
            self.context.add_init_script("""
                // Overwrite the `navigator.webdriver` property
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                // Overwrite the `plugins` property to use a custom getter
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                
                // Overwrite the `languages` property to use a custom getter
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
                
                // Pass the Chrome Test
                window.chrome = {
                    runtime: {},
                };
            """)
            
            # Create new page
            self.page = self.context.new_page()
            
            # Set default timeout
            self.page.set_default_timeout(Config.PAGE_LOAD_TIMEOUT * 1000)  # Convert to milliseconds
            
            self.logger.info("Playwright browser initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Playwright browser: {str(e)}")
            return False
    
    def navigate_to_zoho_demo(self):
        """Navigate to Zoho Books demo page."""
        try:
            self.logger.info(f"Navigating to {Config.ZOHO_BOOKS_DEMO_URL}")
            
            # Navigate to the page with 60 second timeout
            response = self.page.goto(Config.ZOHO_BOOKS_DEMO_URL, wait_until='networkidle', timeout=120000)
            
            if response and response.ok:
                self.logger.info(f"Successfully navigated to Zoho Books demo (status: {response.status})")
            else:
                status = response.status if response else "unknown"
                self.logger.warning(f"Navigation completed with status: {status}")
            
            # Wait a bit for JavaScript to initialize
            time.sleep(3)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to navigate to Zoho demo: {str(e)}")
            return False
    
    def navigate_to_invoices(self):
        """Navigate directly to Invoices section."""
        try:
            self.logger.info("Navigating to Invoices...")
            
            # Wait for page to be fully loaded
            self.logger.info("Waiting for page to fully load...")
            self.page.wait_for_load_state('networkidle', timeout=10000)
            
            # Strategy 1: Try direct URL navigation (best for SPAs)
            current_url = self.page.url
            base_url = current_url.split('#')[0] if '#' in current_url else current_url
            invoice_url = f"{base_url}#/invoices?per_page=200"
            
            self.logger.info(f"Attempting direct navigation to: {invoice_url}")
            self.page.goto(invoice_url, wait_until='networkidle')
            time.sleep(3)  # Wait for SPA to render
            
            # Check if URL changed to invoices
            if '#/invoices' in self.page.url:
                self.logger.info("✓ Successfully navigated to Invoices page via direct URL")
                return True
            
            self.logger.warning("Direct URL navigation didn't work, trying to find and click link...")
            
            # Strategy 2: First expand the Sales accordion, then click Invoices
            try:
                self.logger.info("Looking for Sales accordion menu...")
                
                # Find the Sales accordion - it contains the text "Sales" and has nav-link class
                sales_selectors = [
                    "a.nav-link:has-text('Sales')",
                    "text=Sales",
                    ".lhs-accordion a:has-text('Sales')",
                    "xpath=//a[contains(@class, 'nav-link') and contains(., 'Sales')]",
                ]
                
                sales_accordion = None
                for selector in sales_selectors:
                    try:
                        element = self.page.wait_for_selector(selector, state='visible', timeout=5000)
                        if element and element.is_visible():
                            self.logger.info(f"✓ Found Sales accordion using: {selector}")
                            sales_accordion = element
                            break
                    except PlaywrightTimeoutError:
                        continue
                
                if sales_accordion:
                    self.logger.info("Clicking on Sales accordion to expand it...")
                    sales_accordion.click()
                    time.sleep(1)  # Wait for accordion animation
                else:
                    self.logger.warning("Could not find Sales accordion, trying direct invoice link...")
                
            except Exception as e:
                self.logger.warning(f"Error expanding Sales accordion: {e}")
            
            # Now find and click the Invoices link
            invoice_selectors = [
                # Specific selectors for the invoice link
                "a.nav-link[href='#/invoices']",
                "a[href='#/invoices']:has-text('Invoices')",
                ".nav-item a[href='#/invoices']",
                # Text-based selectors
                "a:has-text('Invoices')",
                "text=Invoices",
                # Broader selectors
                "[href*='invoices']",
                "a[href*='#/invoices']",
                # XPath fallbacks
                "xpath=//a[@href='#/invoices' and contains(., 'Invoices')]",
                "xpath=//a[contains(text(), 'Invoices')]",
            ]
            
            invoice_element = None
            for selector in invoice_selectors:
                try:
                    self.logger.info(f"Trying selector: {selector[:50]}...")
                    
                    # Wait for element with short timeout
                    element = self.page.wait_for_selector(
                        selector,
                        state='visible',
                        timeout=5000
                    )
                    
                    if element and element.is_visible():
                        self.logger.info(f"✓ Found visible Invoices link using: {selector[:50]}")
                        invoice_element = element
                        break
                    else:
                        self.logger.info(f"Element found but not visible, trying next selector...")
                        
                except PlaywrightTimeoutError:
                    continue
                except Exception as e:
                    self.logger.warning(f"Error with selector '{selector}': {e}")
                    continue
            
            if not invoice_element:
                self.logger.error("Could not find Invoices link with any selector")
                
                # Debug: Log available links
                try:
                    self.logger.info("Attempting to debug available links...")
                    all_links = self.page.query_selector_all("a")
                    self.logger.info(f"Total links found: {len(all_links)}")
                    
                    visible_links = []
                    for link in all_links[:30]:
                        try:
                            if link.is_visible():
                                text = link.inner_text().strip()
                                href = link.get_attribute('href') or ''
                                if text or href:
                                    visible_links.append(f"'{text}' -> {href}")
                        except:
                            pass
                    
                    self.logger.info(f"Visible links with text ({len(visible_links)}):")
                    for i, link_info in enumerate(visible_links[:15]):
                        self.logger.info(f"  Link {i}: {link_info}")
                        
                except Exception as debug_e:
                    self.logger.warning(f"Could not debug navigation elements: {debug_e}")
                
                return False
            
            # Click the element
            try:
                self.logger.info("Clicking on Invoices link...")
                invoice_element.scroll_into_view_if_needed()
                time.sleep(0.5)
                invoice_element.click()
                
                # Wait for navigation
                self.page.wait_for_load_state('networkidle', timeout=10000)
                time.sleep(2)
                
            except Exception as click_error:
                self.logger.error(f"Failed to click invoice element: {click_error}")
                return False
            
            # Verify we're on the invoices page
            if '#/invoices' in self.page.url or 'invoices' in self.page.url.lower():
                self.logger.info("✓ Successfully navigated to Invoices page")
                return True
            else:
                self.logger.warning(f"Navigation attempted but current URL is: {self.page.url}")
                return False
            
        except PlaywrightTimeoutError:
            self.logger.error("Timeout waiting for navigation elements")
            return False
        except Exception as e:
            self.logger.error(f"Failed to navigate to invoices: {str(e)}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            return False
    
    def wait_for_selector(self, selector, timeout=None, state='visible'):
        """Wait for a selector to be present."""
        if timeout is None:
            timeout = Config.WAIT_TIMEOUT * 1000  # Convert to milliseconds
        
        try:
            element = self.page.wait_for_selector(selector, state=state, timeout=timeout)
            return element
        except PlaywrightTimeoutError:
            self.logger.warning(f"Element not found: {selector}")
            return None
    
    def close(self):
        """Close the browser."""
        try:
            if self.page:
                self.page.close()
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            self.logger.info("Browser closed successfully")
        except Exception as e:
            self.logger.error(f"Error closing browser: {str(e)}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
