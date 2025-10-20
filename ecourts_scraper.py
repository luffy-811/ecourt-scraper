"""
eCourts Cause List Scraper
Fetches court data and downloads cause lists from eCourts India
Uses Selenium for browser automation to bypass API restrictions
"""

import requests
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import time
import random
import base64
from io import BytesIO
from PIL import Image
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import os


class ECourtsScraper:
    """Scraper for eCourts India services using Selenium"""
    
    BASE_URL = "https://services.ecourts.gov.in/ecourtindia_v6/"
    
    def __init__(self, headless: bool = False):
        """
        Initialize scraper with Selenium WebDriver
        
        Args:
            headless: If True, runs browser in background (no window)
        """
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'en-US,en;q=0.9',
            'X-Requested-With': 'XMLHttpRequest'
        })
        self.captcha_image = None
        self.driver = None
        self.headless = headless
        self._driver_initialized = False
    
    def _init_driver(self):
        """Initialize Selenium WebDriver with AGGRESSIVE anti-detection measures"""
        if self._driver_initialized and self.driver:
            return
        
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument('--headless=new')  # New headless mode
            
            # AGGRESSIVE Anti-detection options
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Disable automation flags
            chrome_options.add_argument('--disable-infobars')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-browser-side-navigation')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--no-sandbox')
            
            # Window and display settings
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--start-maximized')
            chrome_options.add_argument('--disable-web-security')
            chrome_options.add_argument('--allow-running-insecure-content')
            
            # More realistic user agent (latest Chrome)
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # Add preferences to appear more human-like
            prefs = {
                "credentials_enable_service": False,
                "profile.password_manager_enabled": False,
                "profile.default_content_setting_values.notifications": 2,
            }
            chrome_options.add_experimental_option("prefs", prefs)
            
            # Install and setup ChromeDriver automatically
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute MULTIPLE scripts to hide ALL automation indicators
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': '''
                    // Hide webdriver property
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    });
                    
                    // Override the plugins array
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5]
                    });
                    
                    // Override languages
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['en-US', 'en']
                    });
                    
                    // Chrome runtime
                    window.chrome = {
                        runtime: {}
                    };
                    
                    // Permissions
                    const originalQuery = window.navigator.permissions.query;
                    window.navigator.permissions.query = (parameters) => (
                        parameters.name === 'notifications' ?
                            Promise.resolve({ state: Notification.permission }) :
                            originalQuery(parameters)
                    );
                '''
            })
            
            self._driver_initialized = True
            print("✓ Browser initialized with AGGRESSIVE anti-detection measures")
        except Exception as e:
            print(f"Error initializing browser: {e}")
            raise
    
    def close(self):
        """Close the browser"""
        if self.driver:
            try:
                self.driver.quit()
                self._driver_initialized = False
                print("✓ Browser closed")
            except:
                pass
    
    def test_ecourts_availability(self) -> tuple[bool, str]:
        """Test if eCourts website is accessible"""
        try:
            print("🔍 Testing eCourts website availability...")
            response = self.session.get(self.BASE_URL, timeout=10)
            
            if response.status_code == 200:
                content = response.text.lower()
                if "invalid request" in content or "something wrong" in content:
                    return False, "eCourts is returning 'Invalid Request' error. Website may be blocking access or under maintenance."
                elif "ecourts" in content or "supreme court" in content:
                    print("✓ eCourts website is accessible")
                    return True, "eCourts website is accessible"
                else:
                    return False, "eCourts website returned unexpected content"
            else:
                return False, f"eCourts website returned status code {response.status_code}"
        except requests.exceptions.Timeout:
            return False, "Connection timeout - eCourts website is not responding"
        except requests.exceptions.ConnectionError:
            return False, "Connection error - Cannot reach eCourts website. Check internet connection."
        except Exception as e:
            return False, f"Error checking eCourts availability: {str(e)}"
    
    def _save_debug_info(self, prefix: str = "debug"):
        """Save screenshot and page source for debugging"""
        try:
            if self.driver:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                
                # Save screenshot
                screenshot_path = f"{prefix}_screenshot_{timestamp}.png"
                self.driver.save_screenshot(screenshot_path)
                print(f"📸 Screenshot saved: {screenshot_path}")
                
                # Save page source
                html_path = f"{prefix}_page_{timestamp}.html"
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(self.driver.page_source)
                print(f"💾 Page source saved: {html_path}")
                
                # Save current URL
                print(f"🔗 Current URL: {self.driver.current_url}")
                
                return True
        except Exception as e:
            print(f"Could not save debug info: {e}")
        return False
    
    def __del__(self):
        """Cleanup on deletion"""
        self.close()
        
    def get_states(self) -> List[Dict]:
        """Fetch list of all states from embedded HTML"""
        try:
            from bs4 import BeautifulSoup
            
            # Access the main page to get embedded states
            main_url = f"{self.BASE_URL}?p=cause_list/index"
            response = self.session.get(main_url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # States are embedded in the HTML dropdown with id='sess_state_code'
                state_select = soup.find('select', {'id': 'sess_state_code'})
                
                if state_select:
                    states = []
                    for option in state_select.find_all('option'):
                        value = option.get('value')
                        text = option.text.strip()
                        # Skip the default "Select state" option
                        if value and value != '0':
                            states.append({
                                'code': value,
                                'name': text
                            })
                    
                    return sorted(states, key=lambda x: x['name'])
                else:
                    print("Could not find state dropdown in HTML")
                    return []
            else:
                print(f"HTTP {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error fetching states: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_districts(self, state_code: str) -> List[Dict]:
        """Fetch districts for a given state using Selenium"""
        try:
            self._init_driver()
            
            # Navigate to the page if not already there
            if not self.driver.current_url.startswith(self.BASE_URL):
                self.driver.get(f"{self.BASE_URL}?p=cause_list/index")
                time.sleep(2)
            
            # Select the state
            state_select = Select(self.driver.find_element(By.ID, "sess_state_code"))
            state_select.select_by_value(state_code)
            
            # Wait for districts to load
            time.sleep(2)
            
            # Get district dropdown
            district_select = Select(WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "sess_dist_code"))
            ))
            
            # Extract districts
            districts = []
            for option in district_select.options:
                value = option.get_attribute("value")
                text = option.text.strip()
                if value and value != "0":
                    districts.append({
                        'code': value,
                        'name': text
                    })
            
            print(f"✓ Loaded {len(districts)} districts")
            return sorted(districts, key=lambda x: x['name'])
            
        except Exception as e:
            print(f"Error fetching districts: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_court_complexes(self, state_code: str, district_code: str) -> List[Dict]:
        """Fetch court complexes for a given state and district using Selenium"""
        try:
            self._init_driver()
            
            # Navigate to the page if not already there
            if not self.driver.current_url.startswith(self.BASE_URL):
                self.driver.get(f"{self.BASE_URL}?p=cause_list/index")
                time.sleep(2)
            
            # Select the state
            state_select = Select(self.driver.find_element(By.ID, "sess_state_code"))
            if state_select.first_selected_option.get_attribute("value") != state_code:
                state_select.select_by_value(state_code)
                time.sleep(2)
            
            # Select the district
            district_select = Select(WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "sess_dist_code"))
            ))
            district_select.select_by_value(district_code)
            
            # Wait for complexes to load
            time.sleep(2)
            
            # Get court complex dropdown
            complex_select = Select(WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "court_complex_code"))
            ))
            
            # Extract complexes
            complexes = []
            for option in complex_select.options:
                value = option.get_attribute("value")
                text = option.text.strip()
                if value and value != "0":
                    complexes.append({
                        'code': value,
                        'name': text
                    })
            
            print(f"✓ Loaded {len(complexes)} court complexes")
            return sorted(complexes, key=lambda x: x['name'])
            
        except Exception as e:
            print(f"Error fetching court complexes: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_courts(self, state_code: str, district_code: str, complex_code: str) -> List[Dict]:
        """Fetch courts for a given court complex using Selenium"""
        try:
            self._init_driver()
            
            # Navigate to the page if not already there
            if not self.driver.current_url.startswith(self.BASE_URL):
                self.driver.get(f"{self.BASE_URL}?p=cause_list/index")
                time.sleep(2)
            
            # Select the state
            state_select = Select(self.driver.find_element(By.ID, "sess_state_code"))
            if state_select.first_selected_option.get_attribute("value") != state_code:
                state_select.select_by_value(state_code)
                time.sleep(2)
            
            # Select the district
            district_select = Select(WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "sess_dist_code"))
            ))
            if district_select.first_selected_option.get_attribute("value") != district_code:
                district_select.select_by_value(district_code)
                time.sleep(2)
            
            # Select the court complex
            complex_select = Select(WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "court_complex_code"))
            ))
            complex_select.select_by_value(complex_code)
            
            # Wait for courts to load
            time.sleep(2)
            
            # Get court dropdown (try multiple possible IDs)
            court_select = None
            for court_id in ["CL_court_no", "court_est_code", "court_code"]:
                try:
                    court_select = Select(WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.ID, court_id))
                    ))
                    print(f"✓ Found court dropdown with ID: {court_id}")
                    break
                except:
                    continue
            
            if not court_select:
                raise Exception("Could not find court dropdown element")
            
            # Extract courts
            courts = []
            for option in court_select.options:
                value = option.get_attribute("value")
                text = option.text.strip()
                if value and value != "0":
                    courts.append({
                        'code': value,
                        'name': text
                    })
            
            print(f"✓ Loaded {len(courts)} courts")
            return courts
            
        except Exception as e:
            print(f"Error fetching courts: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _warm_up_session(self):
        """Warm up browser session by browsing like a human (reduces detection)"""
        try:
            print("🔥 Warming up session - browsing like a human...")
            
            # Visit homepage first
            self.driver.get(self.BASE_URL)
            time.sleep(random.uniform(3.0, 5.0))
            
            # Scroll down a bit (humans do this)
            self.driver.execute_script("window.scrollTo(0, 300);")
            time.sleep(random.uniform(1.0, 2.0))
            
            # Scroll back up
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(random.uniform(1.0, 2.0))
            
            # Move mouse around (if possible)
            try:
                from selenium.webdriver.common.action_chains import ActionChains
                action = ActionChains(self.driver)
                action.move_by_offset(100, 100).perform()
                time.sleep(0.5)
                action.move_by_offset(-100, -100).perform()
            except:
                pass
            
            print("✓ Session warmed up - should look more human-like now")
        except Exception as e:
            print(f"⚠️ Warning: Could not warm up session: {e}")
    
    def get_captcha(self) -> Tuple[Optional[Image.Image], str]:
        """Fetch CAPTCHA image using Selenium with multiple fallback strategies"""
        
        # Strategy 1: Try with clicking through navigation menu (simulates human)
        try:
            self._init_driver()
            
            # WARM UP: Browse the site like a human first
            self._warm_up_session()
            
            print("🔄 Strategy 1: Loading via homepage with human-like navigation...")
            
            # We're already on homepage from warm-up, no need to navigate again
            # Just wait a bit more
            delay = random.uniform(2.0, 3.0)
            time.sleep(delay)
            
            # Check if homepage loaded correctly
            page_source = self.driver.page_source.lower()
            if "invalid request" not in page_source and "something wrong" not in page_source:
                print("✓ Homepage loaded successfully")
                
                # Random delay before clicking (1-2 seconds)
                time.sleep(random.uniform(1.0, 2.0))
                
                # Try to find and click "Cause List" link (simulating human)
                try:
                    # Look for various possible link texts
                    possible_links = ["cause list", "causelist", "daily cause list"]
                    for link_text in possible_links:
                        try:
                            links = self.driver.find_elements(By.PARTIAL_LINK_TEXT, link_text)
                            if links:
                                links[0].click()
                                print(f"✓ Clicked '{link_text}' link")
                                # Random delay after clicking
                                time.sleep(random.uniform(2.5, 4.0))
                                break
                        except:
                            continue
                except:
                    # If clicking fails, try direct navigation
                    print("⚠️ Could not click link, trying direct navigation...")
                    self.driver.get(f"{self.BASE_URL}?p=cause_list/index")
                    time.sleep(random.uniform(3.0, 4.5))
                
                # Check if we're on the right page now
                page_source = self.driver.page_source.lower()
                if "invalid request" not in page_source and "something wrong" not in page_source:
                    # Try to find CAPTCHA
                    try:
                        print("🔍 Looking for CAPTCHA image...")
                        # Random delay before looking for CAPTCHA
                        time.sleep(random.uniform(1.0, 2.0))
                        
                        captcha_img = WebDriverWait(self.driver, 10).until(
                            EC.presence_of_element_located((By.ID, "captcha_image"))
                        )
                        time.sleep(random.uniform(0.5, 1.5))
                        captcha_png = captcha_img.screenshot_as_png
                        img = Image.open(BytesIO(captcha_png))
                        self.captcha_image = img
                        timestamp = str(int(time.time() * 1000))
                        print("✓ CAPTCHA loaded successfully (Strategy 1 - Human-like)")
                        return img, timestamp
                    except:
                        pass
        except Exception as e:
            print(f"✗ Strategy 1 failed: {e}")
        
        # Strategy 2: Try direct navigation with longer wait
        try:
            print("🔄 Strategy 2: Direct navigation with extended wait...")
            self.driver.get(f"{self.BASE_URL}?p=cause_list/index")
            # Random longer wait (4-6 seconds)
            time.sleep(random.uniform(4.0, 6.0))
            
            page_source = self.driver.page_source.lower()
            if "invalid request" not in page_source and "something wrong" not in page_source:
                try:
                    print("🔍 Looking for CAPTCHA image...")
                    captcha_img = WebDriverWait(self.driver, 15).until(
                        EC.presence_of_element_located((By.ID, "captcha_image"))
                    )
                    time.sleep(2)
                    captcha_png = captcha_img.screenshot_as_png
                    img = Image.open(BytesIO(captcha_png))
                    self.captcha_image = img
                    timestamp = str(int(time.time() * 1000))
                    print("✓ CAPTCHA loaded successfully (Strategy 2)")
                    return img, timestamp
                except:
                    pass
        except Exception as e:
            print(f"✗ Strategy 2 failed: {e}")
        
        # Strategy 3: Try HTTP fallback method (no browser)
        try:
            print("🔄 Strategy 3: Trying HTTP fallback...")
            timestamp = str(int(time.time() * 1000))
            
            # First get the main page to establish session
            self.session.get(self.BASE_URL, timeout=10)
            time.sleep(1)
            
            # Get the cause list page
            response = self.session.get(f"{self.BASE_URL}?p=cause_list/index", timeout=10)
            time.sleep(1)
            
            # Now get CAPTCHA
            url = f"{self.BASE_URL}vendor/securimage/securimage_show.php?{timestamp}"
            captcha_response = self.session.get(url, timeout=10)
            
            if captcha_response.status_code == 200:
                img = Image.open(BytesIO(captcha_response.content))
                self.captcha_image = img
                print("✓ CAPTCHA loaded successfully (Strategy 3 - HTTP)")
                return img, timestamp
        except Exception as e:
            print(f"✗ Strategy 3 failed: {e}")
        
        # All strategies failed
        error_msg = (
            "❌ All CAPTCHA loading strategies failed.\n\n"
            "eCourts is blocking automated access. This can happen due to:\n\n"
            "1. **Rate Limiting** - Too many requests detected\n"
            "   → Solution: Wait 5-10 minutes and try again\n\n"
            "2. **Security Block** - Website blocking automation\n"
            "   → Solution: Try manual access first at:\n"
            "   https://services.ecourts.gov.in/ecourtindia_v6/\n\n"
            "3. **Website Maintenance** - Server temporarily down\n"
            "   → Solution: Try after 30 minutes to few hours\n\n"
            "4. **Network Issues** - Firewall or connection problems\n"
            "   → Solution: Check internet, try different network\n\n"
            "RECOMMENDED ACTION:\n"
            "• Close this application completely\n"
            "• Wait 5-10 minutes (set a timer)\n"
            "• Try accessing eCourts website manually in browser first\n"
            "• If manual access works, restart this application\n"
            "• If manual access fails, eCourts is down - try later"
        )
        
        print(f"✗ {error_msg}")
        raise Exception(error_msg)
    
    def get_cause_list(self, state_code: str, district_code: str, complex_code: str,
                      court_code: str, date_str: str, captcha: str, 
                      list_type: str = "civil") -> Optional[Dict]:
        """
        Fetch cause list for a specific court and date using Selenium
        
        Args:
            state_code: State code
            district_code: District code
            complex_code: Court complex code
            court_code: Court code
            date_str: Date in DD-MM-YYYY format
            captcha: CAPTCHA text
            list_type: 'civil' or 'criminal'
        
        Returns:
            Dictionary with cause list HTML or None
        """
        try:
            self._init_driver()
            
            # IMPORTANT: Use the SAME browser session that loaded the CAPTCHA
            # Don't navigate away if we already have a session
            current_url = self.driver.current_url
            print(f"📍 Current URL: {current_url}")
            
            # Check if we're already on the cause list page
            if "cause_list" not in current_url or "invalid request" in self.driver.page_source.lower():
                print("🔄 Navigating to cause list page...")
                
                # If not on cause list, and we don't have a CAPTCHA loaded yet,
                # this is likely the first time. Do a slow, human-like navigation.
                if not self.captcha_image:
                    print("⚠️ No CAPTCHA loaded yet - this seems like first access")
                    print("❌ ERROR: You must click 'Load CAPTCHA' button FIRST!")
                    return {'error': "❌ Wrong Order!\n\nYou must click 'Load CAPTCHA' button FIRST before clicking 'Show Cause List'.\n\nCorrect order:\n1. Fill all fields (State, District, etc.)\n2. Click 'Load CAPTCHA' button\n3. Enter the CAPTCHA code\n4. Click 'Show Cause List'\n\nPlease start over by clicking 'Load CAPTCHA' first.", 'success': False}
                
                # Navigate with random delay
                self.driver.get(f"{self.BASE_URL}?p=cause_list/index")
                time.sleep(random.uniform(4.0, 6.0))  # Longer delay
            else:
                print("✓ Already on cause list page, using existing session")
                time.sleep(random.uniform(1.5, 2.5))
            
            # Check for "Invalid Request" error before proceeding
            page_source = self.driver.page_source.lower()
            if "invalid request" in page_source or "something wrong" in page_source:
                print("✗ Page shows 'Invalid Request' - eCourts is blocking automation")
                self._save_debug_info("invalid_request_before_fill")
                
                # Check if this is immediate blocking (within 10 seconds of CAPTCHA load)
                return {'error': "❌ eCourts Anti-Bot Blocking Detected\n\neCourts is showing 'Invalid Request' immediately.\n\nThis happens because:\n1. eCourts detected Selenium/automation\n2. Too many attempts in short time (rate limiting)\n3. Session was flagged as suspicious\n\nSOLUTIONS TO TRY:\n\n1. WAIT: Close app, wait 5-10 minutes, try again\n2. TIMING: Try during off-peak hours (early morning/late evening)\n3. SLOW DOWN: Don't click too fast between Load CAPTCHA and Submit\n4. RESTART: Kill all Chrome processes and start fresh\n\nTo restart:\n• Close this application\n• Open PowerShell and run: taskkill /F /IM chrome.exe /T\n• Wait 5-10 minutes\n• Try again", 'success': False}
            
            # Wait for page to fully load before interacting with elements
            print("⏳ Waiting for page to load...")
            time.sleep(random.uniform(2.0, 3.0))
            
            # Wait for state dropdown to be present and visible
            print("🔍 Looking for state dropdown...")
            state_select = Select(WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "sess_state_code"))
            ))
            state_select.select_by_value(state_code)
            print(f"✓ Selected state: {state_code}")
            time.sleep(random.uniform(1.5, 2.5))
            
            # Select district
            district_select = Select(WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "sess_dist_code"))
            ))
            district_select.select_by_value(district_code)
            print(f"✓ Selected district: {district_code}")
            time.sleep(random.uniform(1.5, 2.5))
            
            # Select court complex
            complex_select = Select(WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "court_complex_code"))
            ))
            complex_select.select_by_value(complex_code)
            print(f"✓ Selected complex: {complex_code}")
            time.sleep(random.uniform(1.5, 2.5))
            
            # Select court (try multiple possible IDs)
            court_select = None
            for court_id in ["CL_court_no", "court_est_code", "court_code"]:
                try:
                    court_select = Select(WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.ID, court_id))
                    ))
                    break
                except:
                    continue
            
            if not court_select:
                raise Exception("Could not find court dropdown")
            
            court_select.select_by_value(court_code)
            print(f"✓ Selected court: {court_code}")
            time.sleep(random.uniform(1.0, 2.0))
            
            # Enter date (try multiple possible IDs)
            date_input = None
            for date_id in ["causelist_date", "r_date", "date"]:
                try:
                    date_input = self.driver.find_element(By.ID, date_id)
                    break
                except:
                    continue
            
            if not date_input:
                raise Exception("Could not find date input field")
            
            date_input.clear()
            time.sleep(0.5)
            date_input.send_keys(date_str)
            print(f"✓ Entered date: {date_str}")
            time.sleep(random.uniform(1.0, 1.5))
            
            # Enter CAPTCHA (try multiple possible IDs)
            captcha_input = None
            for captcha_id in ["captcha_code", "captcha", "cap_code", "captchaCode", "code"]:
                try:
                    captcha_input = self.driver.find_element(By.ID, captcha_id)
                    break
                except:
                    continue
            
            if not captcha_input:
                raise Exception("Could not find CAPTCHA input field")
            
            captcha_input.clear()
            time.sleep(0.5)
            captcha_input.send_keys(captcha)
            print(f"✓ Entered CAPTCHA: {captcha}")
            time.sleep(random.uniform(1.0, 2.0))
            
            print(f"✓ All fields filled successfully")
            print(f"📝 Summary - State: {state_code}, District: {district_code}, Complex: {complex_code}")
            print(f"📝 Court: {court_code}, Date: {date_str}, Type: {list_type}")
            
            # Small delay before clicking submit button (human-like)
            time.sleep(random.uniform(0.5, 1.5))
            
            # Click the appropriate button (try multiple possible IDs/methods)
            button_clicked = False
            
            # Try by name attribute first (more reliable)
            try:
                button_name = "civil_button" if list_type == "civil" else "criminal_button"
                button = self.driver.find_element(By.NAME, button_name)
                button.click()
                button_clicked = True
                print(f"✓ Clicked button by name: {button_name}")
            except:
                pass
            
            # Try by ID if name didn't work
            if not button_clicked:
                button_ids = ["civil_button", "criminal_button"] if list_type == "civil" else ["criminal_button", "civil_button"]
                for btn_id in button_ids:
                    try:
                        button = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.ID, btn_id))
                        )
                        button.click()
                        button_clicked = True
                        print(f"✓ Clicked button with ID: {btn_id}")
                        break
                    except:
                        continue
            
            # Try by button text if ID didn't work
            if not button_clicked:
                button_text = "Civil" if list_type == "civil" else "Criminal"
                try:
                    buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    for btn in buttons:
                        if button_text.lower() in btn.text.lower():
                            btn.click()
                            button_clicked = True
                            print(f"✓ Clicked button with text: {btn.text}")
                            break
                except:
                    pass
            
            # Try by input type="submit" with value matching
            if not button_clicked:
                try:
                    inputs = self.driver.find_elements(By.XPATH, "//input[@type='submit' or @type='button']")
                    for inp in inputs:
                        value = inp.get_attribute("value") or ""
                        if list_type.lower() in value.lower():
                            inp.click()
                            button_clicked = True
                            print(f"✓ Clicked input button: {value}")
                            break
                except:
                    pass
            
            if not button_clicked:
                raise Exception(f"Could not find or click {list_type} button")
            
            # Wait for results to load - use explicit waits for actual content
            print("⏳ Waiting for results to load...")
            
            # Small initial wait
            time.sleep(random.uniform(2.0, 3.0))
            
            # Check for JavaScript alerts immediately
            try:
                WebDriverWait(self.driver, 2).until(EC.alert_is_present())
                alert = self.driver.switch_to.alert
                alert_text = alert.text
                print(f"✗ Alert detected: {alert_text}")
                alert.accept()
                
                # Save debug info
                self._save_debug_info("alert_error")
                
                return {'error': f"❌ Form Error: {alert_text}\n\nPlease check your inputs and try again.", 'success': False}
            except:
                pass  # No alert, continue
            
            # Wait for page to finish loading (check for common result indicators)
            max_wait = 12
            result_found = False
            error_found = False
            
            for i in range(max_wait):
                time.sleep(1)
                page_source = self.driver.page_source.lower()
                
                # Check for "Invalid Request" error FIRST (most common issue)
                if "invalid request" in page_source or "something wrong" in page_source:
                    error_found = True
                    print("✗ 'Invalid Request' error detected in response")
                    self._save_debug_info("invalid_request_after_submit")
                    
                    return {'error': 
                        "❌ Invalid Request Error\n\n"
                        "eCourts rejected the form submission with 'Invalid Request'.\n\n"
                        "This happens when:\n"
                        "1. CAPTCHA session expired (you took too long)\n"
                        "2. CAPTCHA was entered incorrectly\n"
                        "3. Form token/session is invalid\n"
                        "4. Server detected automation and blocked request\n\n"
                        "SOLUTION:\n"
                        "• Click 'Load CAPTCHA' button again\n"
                        "• Get a FRESH CAPTCHA (don't reuse old one)\n"
                        "• Enter CAPTCHA quickly and accurately\n"
                        "• Click 'Show Cause List' within 30 seconds\n"
                        "• If error persists, wait 2-3 minutes and try again\n\n"
                        "💡 TIP: The faster you go from Load→Enter→Submit, the better!",
                        'success': False}
                
                # Check for other error indicators
                error_indicators = [
                    "invalid captcha", "wrong captcha", "captcha code is wrong",
                    "captcha is expired", "please enter valid captcha",
                    "invalid date", "date is required", "please enter date",
                    "please select", "field is required"
                ]
                
                for indicator in error_indicators:
                    if indicator in page_source:
                        error_found = True
                        print(f"✗ Error detected: {indicator}")
                        
                        # Save debug information
                        self._save_debug_info("form_error")
                        
                        # Return user-friendly error message
                        if "captcha" in indicator:
                            return {'error': "❌ CAPTCHA Error\n\nThe CAPTCHA code is incorrect or expired.\n\nSOLUTION:\n• Click 'Load CAPTCHA' to get a fresh one\n• Enter it carefully (case-sensitive)\n• Submit within 30 seconds", 'success': False}
                        elif "date" in indicator:
                            return {'error': "❌ Date Error\n\nInvalid date or date format.\n\nSOLUTION:\n• Use DD-MM-YYYY format (e.g., 20-10-2025)\n• Ensure date is valid\n• Try today's date or recent date", 'success': False}
                        elif "select" in indicator or "required" in indicator:
                            return {'error': "❌ Form Error\n\nSome required fields are missing.\n\nSOLUTION:\n• Ensure all dropdowns are selected\n• Verify State, District, Complex, Court are filled\n• Check date and CAPTCHA are entered", 'success': False}
                        else:
                            return {'error': f"Error: {indicator}", 'success': False}
                
                # Check for success indicators (result table, data div, etc.)
                success_indicators = [
                    "<table", "class=\"table\"", "cause list", 
                    "sr. no", "case number", "petitioner", "respondent"
                ]
                
                indicator_count = sum(1 for ind in success_indicators if ind in page_source)
                
                if indicator_count >= 3:  # Multiple indicators suggest real results
                    result_found = True
                    print(f"✓ Results detected (found {indicator_count} indicators)")
                    break
                
                if i < max_wait - 1:
                    print(f"   Waiting... ({i+1}/{max_wait})")
            
            # Final check for error messages in visible elements
            if not result_found:
                error_message = None
                
                # Check error class elements
                try:
                    error_elems = self.driver.find_elements(By.CLASS_NAME, "error")
                    for elem in error_elems:
                        if elem.is_displayed() and elem.text.strip():
                            error_message = elem.text
                            print(f"✗ Error element: {error_message}")
                            break
                except:
                    pass
                
                # Check alert-danger elements
                if not error_message:
                    try:
                        alert_elems = self.driver.find_elements(By.CLASS_NAME, "alert-danger")
                        for elem in alert_elems:
                            if elem.is_displayed() and elem.text.strip():
                                error_message = elem.text
                                print(f"✗ Alert element: {error_message}")
                                break
                    except:
                        pass
                
                # Check for "Invalid Request" error specifically
                if not error_message:
                    page_source_check = self.driver.page_source.lower()
                    if "invalid request" in page_source_check or "something wrong" in page_source_check:
                        error_message = "Invalid Request - Session expired or CAPTCHA timed out"
                        print(f"✗ {error_message}")
                
                if error_message:
                    # Save debug information
                    self._save_debug_info("error_element")
                    
                    # Provide helpful error message for common issues
                    if "invalid request" in error_message.lower():
                        return {'error': "❌ Invalid Request Error\n\nThis usually happens when:\n1. CAPTCHA expired (load fresh CAPTCHA)\n2. Session timed out (restart the application)\n3. Form wasn't submitted properly\n\nPlease try again with a FRESH CAPTCHA.", 'success': False}
                    else:
                        return {'error': error_message, 'success': False}
            
            # Get the final page source
            html_content = self.driver.page_source
            
            # Final validation - check if we have meaningful content
            content_lower = html_content.lower()
            
            # Check for "no record" messages
            no_data_phrases = ["no record found", "no cause list available", "no data available"]
            for phrase in no_data_phrases:
                if phrase in content_lower:
                    print(f"✗ {phrase}")
                    return {'error': f"No cause list found for the selected date and court ({phrase})", 'success': False}
            
            # Look for actual table data
            has_table = "<table" in content_lower or "class=\"table\"" in content_lower
            has_data_keywords = any(kw in content_lower for kw in ["case number", "petitioner", "respondent", "sr. no", "sr.no"])
            
            if not has_table and not has_data_keywords:
                print("✗ No recognizable cause list data found in response")
                
                # Save debug information
                self._save_debug_info("no_data")
                
                return {'error': "⚠️ No cause list data found. Either:\n1. No cases are scheduled for this date\n2. The CAPTCHA was incorrect\n3. The page didn't load properly\n\nPlease try again with a fresh CAPTCHA.", 'success': False}
            
            print("✓ Cause list fetched successfully!")
            
            # Save success debug info
            self._save_debug_info("success")
            
            return {'html': html_content, 'success': True}
            
        except Exception as e:
            print(f"✗ Exception occurred: {e}")
            import traceback
            traceback.print_exc()
            
            # Save debug information on exception
            self._save_debug_info("exception")
            
            # Return error with helpful message
            error_str = str(e)
            if "element" in error_str.lower() and "not found" in error_str.lower():
                return {'error': f"❌ Page Element Error - Could not find required field on page. The website structure may have changed. Error: {error_str}", 'success': False}
            elif "timeout" in error_str.lower():
                return {'error': f"❌ Timeout Error - Page took too long to load. Please check your internet connection and try again.", 'success': False}
            else:
                return {'error': f"❌ Unexpected Error - {error_str}", 'success': False}
    
    def download_cause_list_pdf(self, state_code: str, district_code: str, 
                               complex_code: str, court_code: str, date_str: str,
                               captcha: str, list_type: str, output_path: str) -> tuple[bool, str]:
        """
        Download cause list as PDF
        
        Args:
            state_code: State code
            district_code: District code
            complex_code: Court complex code
            court_code: Court code
            date_str: Date in DD-MM-YYYY format
            captcha: CAPTCHA text
            list_type: 'civil' or 'criminal'
            output_path: Path to save PDF file
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            from pdf_generator import convert_html_to_pdf
            
            # First get the cause list HTML
            cause_list = self.get_cause_list(
                state_code, district_code, complex_code, 
                court_code, date_str, captcha, list_type
            )
            
            if not cause_list:
                return False, "Failed to fetch cause list from server. Please check your internet connection."
            
            # Check if there was an error
            if isinstance(cause_list, dict) and not cause_list.get('success', False):
                error_msg = cause_list.get('error', 'Unknown error')
                return False, f"Error: {error_msg}"
            
            # Extract HTML content
            html_content = cause_list.get('html', '')
            
            if not html_content:
                # Try to extract from other possible fields
                if isinstance(cause_list, dict):
                    # Check if there's an error message
                    if 'error' in cause_list:
                        return False, f"Error: {cause_list['error']}"
                    # Convert dict to HTML if it's structured data
                    html_content = self._dict_to_html(cause_list)
                else:
                    return False, "No content in cause list response"
            
            # Convert HTML to PDF
            success, message = convert_html_to_pdf(html_content, output_path)
            return success, message
            
        except Exception as e:
            error_msg = f"Error downloading PDF: {e}"
            print(error_msg)
            return False, error_msg
    
    def _dict_to_html(self, data: dict) -> str:
        """Convert dictionary data to HTML table"""
        html = "<div class='cause-list'>"
        html += "<h2>Cause List</h2>"
        
        # If data has specific structure, format accordingly
        if 'cases' in data or 'records' in data:
            cases = data.get('cases') or data.get('records', [])
            if cases:
                html += "<table>"
                # Add headers if first item is dict
                if isinstance(cases[0], dict):
                    html += "<tr>"
                    for key in cases[0].keys():
                        html += f"<th>{key}</th>"
                    html += "</tr>"
                    
                    for case in cases:
                        html += "<tr>"
                        for value in case.values():
                            html += f"<td>{value}</td>"
                        html += "</tr>"
                html += "</table>"
        else:
            # Generic representation
            html += "<table>"
            for key, value in data.items():
                html += f"<tr><th>{key}</th><td>{value}</td></tr>"
            html += "</table>"
        
        html += "</div>"
        return html
    
    def get_all_courts_cause_lists(self, state_code: str, district_code: str,
                                   complex_code: str, date_str: str,
                                   captcha_solver_func=None) -> List[Dict]:
        """
        Get cause lists for all courts in a complex
        
        Args:
            state_code: State code
            district_code: District code
            complex_code: Court complex code
            date_str: Date in DD-MM-YYYY format
            captcha_solver_func: Function to solve CAPTCHA (takes PIL Image, returns text)
        
        Returns:
            List of dictionaries with court info and cause list data
        """
        results = []
        
        # Get all courts in the complex
        courts = self.get_courts(state_code, district_code, complex_code)
        
        if not courts:
            return results
        
        for court in courts:
            print(f"Processing court: {court['name']}")
            
            # Get fresh CAPTCHA for each request
            if captcha_solver_func:
                captcha_img, _ = self.get_captcha()
                if captcha_img:
                    captcha_text = captcha_solver_func(captcha_img)
                else:
                    print(f"Failed to get CAPTCHA for {court['name']}")
                    continue
            else:
                print("No CAPTCHA solver provided")
                continue
            
            # Try both civil and criminal
            for list_type in ['civil', 'criminal']:
                cause_list = self.get_cause_list(
                    state_code, district_code, complex_code,
                    court['code'], date_str, captcha_text, list_type
                )
                
                if cause_list:
                    results.append({
                        'court_code': court['code'],
                        'court_name': court['name'],
                        'list_type': list_type,
                        'date': date_str,
                        'data': cause_list
                    })
                
                # Small delay to avoid overwhelming the server
                time.sleep(1)
        
        return results
