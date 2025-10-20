# eCourts Connectivity Test Script
# Run this to diagnose connection issues

import requests
import time
from datetime import datetime

print("=" * 60)
print("eCourts Connectivity Diagnostic Tool")
print("=" * 60)
print()

BASE_URL = "https://services.ecourts.gov.in/ecourtindia_v6/"

# Test 1: Basic connectivity
print("Test 1: Checking basic internet connectivity...")
try:
    response = requests.get("https://www.google.com", timeout=5)
    if response.status_code == 200:
        print("✓ Internet connection is working")
    else:
        print(f"⚠️ Unexpected status code: {response.status_code}")
except Exception as e:
    print(f"✗ Internet connection failed: {e}")
    print("\nDiagnosis: No internet connection or network issues")
    print("Solution: Check your internet connection")
    exit(1)

print()

# Test 2: eCourts homepage
print("Test 2: Accessing eCourts homepage...")
try:
    start_time = time.time()
    response = requests.get(BASE_URL, timeout=15)
    elapsed = time.time() - start_time
    
    print(f"   Status Code: {response.status_code}")
    print(f"   Response Time: {elapsed:.2f} seconds")
    print(f"   Content Length: {len(response.text)} bytes")
    
    if response.status_code == 200:
        content = response.text.lower()
        
        if "invalid request" in content or "something wrong" in content:
            print("✗ eCourts is returning 'Invalid Request' error")
            print("\nDiagnosis: eCourts is blocking access or under maintenance")
            print("Possible reasons:")
            print("  • Rate limiting (too many requests)")
            print("  • Security block on automated access")
            print("  • Website maintenance")
            print("  • Temporary server issue")
        elif "ecourts" in content or "supreme court" in content:
            print("✓ eCourts homepage is accessible")
        else:
            print("⚠️ Unexpected content (might be a redirect or error page)")
    else:
        print(f"✗ eCourts returned error status: {response.status_code}")
        
except requests.exceptions.Timeout:
    print("✗ Connection timeout - eCourts is not responding")
    print("\nDiagnosis: eCourts server is slow or down")
    print("Solution: Try again later")
    exit(1)
except requests.exceptions.ConnectionError:
    print("✗ Connection error - Cannot reach eCourts")
    print("\nDiagnosis: Network/firewall blocking or eCourts is down")
    print("Solution:")
    print("  • Check if corporate firewall is blocking")
    print("  • Try different network (mobile hotspot)")
    print("  • Wait and try later")
    exit(1)
except Exception as e:
    print(f"✗ Unexpected error: {e}")
    exit(1)

print()

# Test 3: Cause list page
print("Test 3: Accessing cause list page...")
try:
    time.sleep(2)  # Be nice to the server
    response = requests.get(f"{BASE_URL}?p=cause_list/index", timeout=15)
    
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        content = response.text.lower()
        
        if "invalid request" in content or "something wrong" in content:
            print("✗ Cause list page returns 'Invalid Request'")
            print("\n⚠️ THIS IS THE PROBLEM!")
            print("\nDiagnosis: eCourts is specifically blocking cause list access")
            print("\nPossible causes:")
            print("  1. RATE LIMITING - You made too many requests recently")
            print("     Solution: Wait 5-10 minutes, then try again")
            print()
            print("  2. SECURITY BLOCK - eCourts detected automation")
            print("     Solution: Try manual access in browser first:")
            print("     https://services.ecourts.gov.in/ecourtindia_v6/?p=cause_list/index")
            print()
            print("  3. SESSION ISSUE - Need to establish proper session")
            print("     Solution: Restart application, try again")
            print()
            print("  4. MAINTENANCE - Website under maintenance")
            print("     Solution: Wait 30 mins to few hours, try later")
        elif "captcha" in content or "cause list" in content:
            print("✓ Cause list page is accessible")
            print("\n✓ eCourts is working properly!")
            print("\nThe issue might be specific to browser automation.")
            print("Suggestions:")
            print("  • Wait 2-3 minutes between CAPTCHA loads")
            print("  • Restart application before trying")
            print("  • Try during off-peak hours (early morning/evening)")
        else:
            print("⚠️ Page accessible but unexpected content")
    else:
        print(f"✗ Error status: {response.status_code}")
        
except Exception as e:
    print(f"✗ Error: {e}")

print()

# Test 4: CAPTCHA endpoint
print("Test 4: Checking CAPTCHA endpoint...")
try:
    time.sleep(2)
    timestamp = str(int(time.time() * 1000))
    captcha_url = f"{BASE_URL}vendor/securimage/securimage_show.php?{timestamp}"
    response = requests.get(captcha_url, timeout=10)
    
    print(f"   Status Code: {response.status_code}")
    print(f"   Content Type: {response.headers.get('Content-Type', 'Unknown')}")
    
    if response.status_code == 200:
        if 'image' in response.headers.get('Content-Type', ''):
            print("✓ CAPTCHA image is accessible")
        else:
            print("⚠️ CAPTCHA endpoint returns non-image content")
    else:
        print(f"✗ CAPTCHA endpoint error: {response.status_code}")
        
except Exception as e:
    print(f"✗ CAPTCHA test failed: {e}")

print()
print("=" * 60)
print("SUMMARY")
print("=" * 60)

# Final recommendations
print()
print("If you see 'Invalid Request' on cause list page:")
print()
print("IMMEDIATE ACTIONS:")
print("  1. Close the application completely")
print("  2. Wait 5-10 minutes (set a timer!)")
print("  3. Test manual access:")
print("     Open browser → Go to eCourts → Click 'Cause List'")
print("  4. If manual works, restart application")
print("  5. If manual fails, eCourts is down - try later")
print()
print("PREVENTION:")
print("  • Don't click 'Load CAPTCHA' repeatedly")
print("  • Wait 15-20 seconds between attempts")
print("  • Close app after 5-10 uses")
print("  • Use during off-peak hours (8-9 AM or 6-8 PM)")
print()
print(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 60)
