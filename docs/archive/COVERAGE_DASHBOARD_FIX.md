# Coverage Dashboard - Troubleshooting Guide

## ✅ Current status

- **Coverage Report:** Generated ✅
- **Total Coverage:** 46%
- **Files:** 86 HTML files
- **Data Files:** All present

## 📊 Existing files

1. **htmlcov/index.html** - Main dashboard page
2. **htmlcov/status.json** - Coverage data
3. **htmlcov/coverage_html_cb_497bf287.js** - JavaScript for display
4. **htmlcov/style_cb_dca529e9.css** - Styles

## 🔧 Troubleshooting solutions

### If the data is not displayed:

1. **Hard Refresh the browser:**
   - Windows: `Ctrl + F5`
   - Mac: `Cmd + Shift + R`

2. **Check the browser Console:**
   - Open Developer Tools (F12)
   - Check the Console for errors
   - Check the Network tab for missing files

3. **Open the file directly:**
   ```bash
   # Windows
   start htmlcov/index.html
   
   # Or from File Explorer
   # Navigate to htmlcov folder
   # Double-click index.html
   ```

4. **Use an HTTP Server:**
   ```bash
   # The server is running
   http://localhost:8000
   
   # Or run again:
   python scripts/view_coverage.py
   ```

5. **Regenerate the Report:**
   ```bash
   # Delete the old report
   Remove-Item -Recurse -Force htmlcov
   
   # Regenerate
   pytest --cov=app --cov-report=html:htmlcov --cov-report=json:coverage.json
   
   # Open
   start htmlcov/index.html
   ```

## 📈 Checking the data

### Check status.json:
```python
import json
with open('htmlcov/status.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    print(f"Files: {len(data['files'])}")
    # The data should be present
```

### Check Coverage:
- Overall coverage: 46%
- Files with high coverage: `synthetic_data_generator.py` (90%)
- Files with low coverage: `cds/` services (11-24%)

## 🚀 Quick commands

```bash
# Generate and open the dashboard
python scripts/view_coverage.py

# Or manually:
pytest --cov=app --cov-report=html:htmlcov
start htmlcov/index.html
```

## ✅ Checklist

- [x] Coverage report generated
- [x] HTML files exist
- [x] status.json contains data
- [x] JavaScript and CSS exist
- [x] The HTTP server is running

## 💡 Notes

1. **CORS Issues:** If you use file://, the JavaScript may not work. Use an HTTP server.

2. **Browser Cache:** The browser may have cached old files. Do a hard refresh.

3. **File Paths:** Make sure all files are in the same directory.

4. **JavaScript Errors:** If the JavaScript gives errors, the files may be corrupted. Generate them again.

## 📞 If the problem is not solved

1. Check that all files in `htmlcov/` exist
2. Check that the JavaScript gives no errors in the Console
3. Try using a different browser
4. Regenerate the coverage report

