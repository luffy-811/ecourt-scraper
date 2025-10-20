# eCourts Cause List Viewer

A Python application with GUI to fetch and view cause lists from eCourts India in real-time.

## ✨ Features

✅ **Real-time Data Fetching** - Fetches States, Districts, Court Complexes, and Courts live from eCourts  
✅ **On-Screen Display** - View cause lists directly in the application window  
✅ **Multiple View Formats** - Table view, Text view, and HTML source  
✅ **Optional File Saving** - Save results as HTML, Text, or JSON  
✅ **Date Selection** - View cause lists for any date  
✅ **Civil & Criminal Lists** - Support for both types  
✅ **User-Friendly GUI** - Easy-to-use Tkinter interface  
✅ **Browser Automation** - Uses Selenium for reliable data fetching  
✅ **Progress Tracking** - Visual feedback with progress bar and logs

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Chrome browser
- Windows, Linux, or macOS
- Internet connection

### Installation

**1. Install Python Dependencies:**

```powershell
pip install -r requirements.txt
```

All required packages will be installed automatically:
- `requests` - HTTP requests
- `Pillow` - Image handling
- `selenium` - Browser automation
- `webdriver-manager` - Chrome driver management
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML parser

## Usage

### Running the Application

```powershell
python gui_app.py
```

### How to Use

1. **Select Location**:
   - Choose State from dropdown
   - Choose District (loads after state selection)
   - Choose Court Complex (loads after district selection)
   - Choose Court Name (loads after complex selection)

2. **Set Parameters**:
   - Enter date in DD-MM-YYYY format (default is today's date)
   - Select list type: Civil or Criminal
   - (Optional) Check "Download all courts in complex" for bulk download

3. **CAPTCHA Verification**:
   - Click "Load CAPTCHA" button
   - View the CAPTCHA image
   - Enter the CAPTCHA text in the text box

4. **Download**:
   - Click "Download Cause List" button
   - Select download directory
   - Wait for download to complete

### Bulk Download Feature

When you enable "Download all courts in complex", the application will:
- Fetch cause lists for ALL courts in the selected complex
- Download each as a separate PDF file
- Use the same date and list type for all downloads

**Note**: Bulk download requires solving CAPTCHA for each court. Currently, you need to manually enter CAPTCHA. For automation, you would need to integrate an OCR service.

---

## 📁 Project Structure

```
python project/
├── gui_app.py              # Main GUI application (Tkinter)
├── ecourts_scraper.py      # Selenium scraper with browser automation
├── requirements.txt        # Python dependencies
└── README.md              # This documentation
```

**That's it! Just 4 essential files.**

---

## 🔧 Technical Details

### Browser Automation
- Uses **Selenium WebDriver** with Chrome
- Automatically downloads and manages Chrome driver
- Browser runs in background (you'll see it open briefly)
- Handles dynamic content and JavaScript

### Real-Time Data Fetching
- All dropdowns load data live from eCourts website
- No cached or pre-stored data
- Always shows current, up-to-date information
- Cascading selections (each loads the next automatically)

### Smart Error Handling
- **Page Load Monitoring**: Waits for page to fully load (5 seconds)
- **Element Detection**: Tries multiple field IDs for compatibility
- **Error Messages**: Clear, specific error descriptions
- **Debug Files**: Auto-saves screenshots on errors
- **Retry Friendly**: Can load fresh CAPTCHA and try again

---

## 🐛 Troubleshooting

### Issue: "Failed to load states" or dropdowns not loading
**Solution**: 
- Check your internet connection
- Ensure `services.ecourts.gov.in` is accessible
- Wait a bit longer (eCourts server can be slow)
- Restart the application

### Issue: "No such element" error in console
**Solution**:
- Page is still loading - wait longer between selections
- Chrome driver issue - restart the application
- eCourts website structure changed - check for updates

### Issue: "Failed to fetch cause list" after entering CAPTCHA
**Solution**: 
- ⚠️ **Most common**: CAPTCHA was entered incorrectly
  - Check for case sensitivity (A vs a)
  - Look carefully: `0` vs `O`, `1` vs `l` vs `I`, `5` vs `S`, `8` vs `B`
- Load a fresh CAPTCHA and try again
- Check if cause list exists for that date/court
- Verify date format is DD-MM-YYYY

### Issue: Chrome browser doesn't close after use
**Solution**:
- This is normal - browser stays open until you close the app
- Close the main application window to close Chrome
- Or manually close the Chrome window

### Issue: Results window is empty or shows no data
**Solution**:
- No cause list available for that date/court
- Check the "**HTML Source**" tab to see what was returned
- Try a different date or court

### Issue: Can't install dependencies
**Solution**:
```powershell
# Try upgrading pip first
python -m pip install --upgrade pip

# Then install requirements
pip install -r requirements.txt

# If specific package fails, install manually
pip install selenium webdriver-manager Pillow beautifulsoup4 lxml requests
```

## Important Notes

1. **CAPTCHA**: eCourts uses CAPTCHA to prevent automated scraping. You need to manually enter CAPTCHA for each request.

2. **Rate Limiting**: Add delays between bulk downloads to avoid overwhelming the server.

3. **Legal Compliance**: Ensure your use complies with eCourts terms of service and legal requirements.

4. **Data Accuracy**: The cause list displayed may differ from the actual cause list. Always verify with the court administrator.

## Advanced Configuration

### Using OCR for CAPTCHA (Optional)

To automate CAPTCHA solving, you can integrate with OCR libraries:

```python
# Example with pytesseract
import pytesseract
from PIL import Image

def solve_captcha(image: Image.Image) -> str:
    # Preprocess image
    # Use OCR
    text = pytesseract.image_to_string(image)
    return text.strip()
```

### Alternative PDF Libraries

If WeasyPrint doesn't work, you can use alternatives:

1. **pdfkit** (wkhtmltopdf wrapper):
```bash
pip install pdfkit
# Download wkhtmltopdf from: https://wkhtmltopdf.org/downloads.html
```

2. **reportlab** (programmatic PDF generation):
```bash
pip install reportlab
```

## API Endpoints Used

The application interacts with these eCourts API endpoints:

- `/ajax/get_state_ajax.php` - Fetch states
- `/ajax/get_dist_ajax.php` - Fetch districts
- `/ajax/get_complex_ajax.php` - Fetch court complexes
- `/ajax/get_court_ajax.php` - Fetch courts
- `/ajax/get_cause_list_ajax.php` - Fetch cause list
- `/vendor/securimage/securimage_show.php` - Fetch CAPTCHA

## Contributing

Feel free to enhance this application with:
- OCR integration for automatic CAPTCHA solving
- Better error handling
- Export to other formats (Excel, Word)
- Search and filter functionality
- History tracking

## License

This tool is for educational and personal use. Please comply with eCourts terms of service.

## Disclaimer

This application is not affiliated with or endorsed by eCourts India or the Government of India. Use responsibly and ensure compliance with applicable laws and terms of service.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the logs in the application
3. Ensure all dependencies are properly installed

---

**Last Updated**: October 2025
**Version**: 1.0.0
