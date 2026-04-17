# Scholar login automation

This repository contains `automation.py`, a small Selenium script to open the Parvam Scholar student site, attempt an automated login (using credentials placed in the script or environment variables), and keep the browser session open until you cancel it.

Quick start

1. (Optional) Activate your Python virtual environment.
2. Install dependencies:

   pip install -r requirements.txt

3. Edit `automation.py` and set the `EMAIL` and `PASSWORD` variables near the top of the file, or export them as environment variables `SCHOLAR_EMAIL` and `SCHOLAR_PASSWORD`.

4. Run:

   python automation.py

The script will open Chrome, navigate to https://scholar.parvam.in/student-form/register, attempt to locate and submit the login form, wait for a dashboard or logout indicator, then keep the browser open. Type `exit` and press Enter in the console (or press Ctrl+C) to close the browser and end the script.

Notes
- If the site uses a captcha, multi-step auth, or non-standard selectors, you'll need to update the selectors in `automation.py`.
- The script uses `webdriver-manager` if available to fetch a matching chromedriver. If you prefer, install chromedriver manually and ensure it's on your PATH.
