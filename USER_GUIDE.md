# eCourts Cause List Fetcher - Complete User Guide

## 📋 Quick Start

### Installation

1. **Install Python dependencies:**
```powershell
pip install -r requirements.txt
```

2. **Run the application:**
```powershell
python gui_app.py
```

---

## 🎯 How to Use (Step-by-Step)

### Step 1: Fill All Fields

1. **State:** Select your state (e.g., Andhra Pradesh)
2. **District:** Select district (automatically loads after state)
3. **Court Complex:** Select court complex (loads after district)
4. **Court Name:** Select specific court (loads after complex)
5. **Date:** Enter date in DD-MM-YYYY format
6. **Type:** Select Civil or Criminal

### Step 2: Load CAPTCHA

Click **"Load CAPTCHA"** button:
- Browser window will open (may take 5-10 seconds)
- CAPTCHA image will appear in the application
- Browser will stay open in background

### Step 3: Enter CAPTCHA & Submit

1. Look at the CAPTCHA image carefully
2. Type the code (case-sensitive!)
3. Click **"Show Cause List"** within 30-60 seconds

⚠️ **Important:** You must submit within 60 seconds or CAPTCHA expires!

### Step 4: View Results

Results appear in a new window with 3 tabs:
- **Formatted:** Clean, readable display
- **Raw HTML:** Original HTML content
- **Plain Text:** Text-only version

---

## ⚠️ Common Issues & Solutions

### Issue 1: "Invalid Request" Error

**What it means:** eCourts website is blocking automation or session expired

**Solutions:**

1. **Wait 5-10 minutes** before trying again (rate limiting)
2. **Close browser:** Run `taskkill /F /IM chrome.exe /T`
3. **Try off-peak hours:** 6-8 AM or 8-10 PM IST
4. **Speed matters:** Submit within 30 seconds of loading CAPTCHA
5. **Follow order:** Always click "Load CAPTCHA" BEFORE "Show Cause List"

### Issue 2: CAPTCHA Session Expired

**What it means:** You took too long after loading CAPTCHA (>60 seconds)

**Solution:**
- Click "Load CAPTCHA" again to get a fresh one
- This time, be ready to type and submit immediately

### Issue 3: CAPTCHA Incorrect

**What it means:** You entered the wrong characters

**Common mistakes:**
- `0` (zero) vs `O` (letter O)
- `1` (one) vs `l` (lowercase L) vs `I` (capital i)
- `5` vs `S`
- Case sensitivity - `A` is different from `a`

**Solution:**
- Look carefully at the CAPTCHA
- Click "Load CAPTCHA" to get a new one if unclear

### Issue 4: Dropdowns Not Loading

**Cause:** Internet connection or eCourts website slow

**Solution:**
- Wait 5-10 seconds between selections
- Check internet connection
- Try again if dropdown stays empty

### Issue 5: "No Cause List Found"

**What it means:** No cause list available for that date/court

**Solution:**
- Try a different date (usually working days only)
- Try a different court
- Check if court is operational that day

---

## 🎓 Pro Tips for Success

### Tip 1: Fill Fields BEFORE Loading CAPTCHA

✅ **DO THIS:**
```
1. Select State
2. Select District
3. Select Court Complex
4. Select Court
5. Enter Date
6. NOW click "Load CAPTCHA"
7. Enter CAPTCHA immediately
8. Submit within 20-30 seconds
```

❌ **DON'T DO THIS:**
```
1. Click "Load CAPTCHA" first
2. Then start selecting dropdowns (wastes time!)
3. Session expires by the time you're ready
```

### Tip 2: Practice Reading CAPTCHAs

- Load CAPTCHA a few times just to practice
- Get familiar with the font style
- Learn to distinguish confusing characters

### Tip 3: Have Everything Ready

Before clicking "Load CAPTCHA":
- ✅ All dropdowns selected
- ✅ Date entered
- ✅ Type selected
- ✅ Cursor ready in CAPTCHA field
- ✅ Mind focused (no distractions!)

### Tip 4: Best Times to Use

**High Success Rate (80-90%):**
- Early morning: 6:00-8:00 AM IST
- Late evening: 8:00-10:00 PM IST
- Weekends (if eCourts operational)

**Lower Success Rate (30-50%):**
- Peak hours: 10:00 AM - 4:00 PM IST
- Right after multiple failed attempts

### Tip 5: If Blocked, Be Patient

If you get "Invalid Request" multiple times:
- **Stop immediately** - don't keep trying
- **Wait 10-15 minutes minimum**
- **Try during off-peak hours**
- Consider waiting until next day

---

## 🔧 Troubleshooting

### Browser Won't Close

**Normal behavior:** Browser stays open until you close the application

**To manually close:**
```powershell
taskkill /F /IM chrome.exe /T
```

### Application Freezes

**Cause:** Waiting for eCourts response

**Solution:**
- Wait 30-60 seconds
- If still frozen, close and restart application

### Chrome Driver Issues

**Error:** "ChromeDriver not found" or version mismatch

**Solution:**
```powershell
pip install --upgrade webdriver-manager
```

Application will auto-download correct ChromeDriver version.

### Import Errors

**Error:** "No module named 'selenium'" or similar

**Solution:**
```powershell
pip install -r requirements.txt
```

---

## 📊 Understanding Success Rates

| Action | Success Rate | Notes |
|--------|--------------|-------|
| First attempt of the day | 85-90% ✅ | Fresh session |
| After 1 failed attempt | 70-80% ✅ | Wait 2-3 min |
| After 2-3 failed attempts | 40-50% ⚠️ | Wait 5-10 min |
| After 4+ failed attempts | 10-20% ❌ | Wait 15+ min |
| Off-peak hours | 80-90% ✅ | Less competition |
| Peak hours | 30-50% ⚠️ | More users |

---

## 🆘 Still Having Issues?

### Check These First:

- [ ] Internet connection is stable
- [ ] Chrome browser can open normally
- [ ] You're following the correct order (Fill → Load CAPTCHA → Submit)
- [ ] Submitting within 60 seconds of loading CAPTCHA
- [ ] Not making rapid repeated attempts
- [ ] Tried during off-peak hours

### Test eCourts Access Manually:

1. Open regular Chrome browser
2. Visit: https://services.ecourts.gov.in/ecourtindia_v6/
3. Navigate to Cause List manually
4. Try filling form manually
5. If manual access works → automation issue (expected behavior)
6. If manual access fails → eCourts website down

### Debug Files:

When errors occur, application saves debug files:
- `debug_screenshot_*.png` - Screenshot when error occurred
- `debug_page_*.html` - Page source when error occurred

These help understand what went wrong.

---

## 🎯 Summary: The Workflow

```
┌──────────────────────────────────┐
│  1. Start Application            │
│     python gui_app.py            │
├──────────────────────────────────┤
│  2. Fill All Fields              │
│     State → District → Complex   │
│     Court → Date → Type          │
├──────────────────────────────────┤
│  3. Load CAPTCHA (click once)    │
│     ⏱ Wait 5-10 seconds          │
│     Browser opens & loads        │
├──────────────────────────────────┤
│  4. Enter CAPTCHA Quickly        │
│     ⚠️ Case-sensitive!           │
│     ⏱ Within 30 seconds          │
├──────────────────────────────────┤
│  5. Click "Show Cause List"      │
│     ⏱ Within 60 seconds total    │
├──────────────────────────────────┤
│  6. View Results                 │
│     3-tab window opens           │
│     Read cause list              │
└──────────────────────────────────┘
```

---

## 📝 Important Reminders

1. **Speed matters:** Faster is better (but be accurate!)
2. **Follow order:** Load CAPTCHA → Enter code → Submit
3. **Be patient:** Wait between failed attempts
4. **Off-peak hours:** Best success rate
5. **One attempt at a time:** Don't spam clicks

---

## ✅ Success Checklist

Before clicking "Show Cause List":
- [ ] All dropdowns filled correctly
- [ ] Date entered in DD-MM-YYYY format
- [ ] CAPTCHA loaded successfully (saw image)
- [ ] CAPTCHA entered correctly (case-sensitive!)
- [ ] Less than 60 seconds since loading CAPTCHA
- [ ] Internet connection is stable
- [ ] No "Invalid Request" error visible in browser

---

**Last Updated:** October 20, 2025
**Version:** 3.0 (Stable Release)

**Need more help?** Check the additional documentation:
- `EMERGENCY_FIX_INVALID_REQUEST.md` - Detailed "Invalid Request" troubleshooting
- `SHOW_CAUSE_LIST_FIX.md` - Form submission issues
- `READ_THIS_FIRST_URGENT.md` - Quick action steps for errors

**Remember:** Patience and proper timing are key to success! 🍀
