"""
automation.py

Selenium automation to log into the Parvam Scholar student site and keep the
browser session open until the user cancels.

Usage:
 - Edit the EMAIL and PASSWORD variables below and save the file, or set
   the environment variables SCHOLAR_EMAIL and SCHOLAR_PASSWORD before running.
 - Install dependencies: pip install -r requirements.txt
 - Run: python automation.py

The script will try several common selectors to locate the login form. If the
site uses a non-standard flow (JS heavy, OAuth, or a captcha), you'll need to
adapt the selectors accordingly.
"""

import os
import sys
import time
from typing import Optional

from selenium import webdriver
from selenium.common.exceptions import (
	NoSuchElementException,
	TimeoutException,
	ElementClickInterceptedException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
	# webdriver-manager makes it convenient to download a matching chromedriver
	from webdriver_manager.chrome import ChromeDriverManager
except Exception:
	ChromeDriverManager = None


# ----- CONFIG -----
# Fill these values or set environment variables SCHOLAR_EMAIL and SCHOLAR_PASSWORD
EMAIL = ""  # put your email here (or set SCHOLAR_EMAIL env var)
PASSWORD = ""  # put your password here (or set SCHOLAR_PASSWORD env var)

SCHOLAR_URL = "https://scholar.parvam.in/student/login"
IMPLICIT_WAIT = 5
EXPLICIT_WAIT = 15


def get_credentials() -> tuple[str, str]:
	email = EMAIL or os.environ.get("SCHOLAR_EMAIL", "")
	pwd = PASSWORD or os.environ.get("SCHOLAR_PASSWORD", "")
	if not email or not pwd:
		print("WARNING: Email or password is empty. Edit automation.py or set environment variables.")
	return email, pwd


def create_driver() -> webdriver.Chrome:
	options = webdriver.ChromeOptions()
	# Keep browser visible (headful) since user wants to keep session open
	options.add_argument("--start-maximized")

	if ChromeDriverManager is not None:
		service = ChromeService(ChromeDriverManager().install())
		driver = webdriver.Chrome(service=service, options=options)
	else:
		# Fallback: try to use PATH chromedriver
		driver = webdriver.Chrome(options=options)

	driver.implicitly_wait(IMPLICIT_WAIT)
	return driver


def try_click_login_link(driver: webdriver.Chrome) -> None:
	# Some sites show a register page first. Try to find a login link/button.
	candidates = [
		(By.LINK_TEXT, "Login"),
		(By.LINK_TEXT, "Log in"),
		(By.LINK_TEXT, "Sign In"),
		(By.PARTIAL_LINK_TEXT, "Login"),
		(By.XPATH, "//button[contains(., 'Login') or contains(., 'Log in') or contains(., 'Sign In') ]"),
		(By.XPATH, "//a[contains(., 'Login') or contains(., 'Log in') or contains(., 'Sign In') ]"),
	]
	for by, val in candidates:
		try:
			el = driver.find_element(by, val)
			try:
				el.click()
				print(f"Clicked login link/button: {val}")
				time.sleep(1)
				return
			except ElementClickInterceptedException:
				print("Login element found but click was intercepted; trying JavaScript click.")
				driver.execute_script("arguments[0].click();", el)
				time.sleep(1)
				return
		except NoSuchElementException:
			continue


def find_and_fill_credentials(driver: webdriver.Chrome, email: str, pwd: str) -> bool:
	# Try a set of common selectors for email and password fields
	email_selectors = [
		(By.CSS_SELECTOR, "input[type='email']"),
		(By.NAME, "email"),
		(By.ID, "email"),
		(By.CSS_SELECTOR, "input[name*='email']"),
		(By.XPATH, "//input[contains(@placeholder, 'Email') or contains(@placeholder, 'email')]")
	]
	password_selectors = [
		(By.CSS_SELECTOR, "input[type='password']"),
		(By.NAME, "password"),
		(By.ID, "password"),
		(By.CSS_SELECTOR, "input[name*='password']"),
		(By.XPATH, "//input[contains(@placeholder, 'Password') or contains(@placeholder, 'password')]")
	]

	email_el = None
	pwd_el = None
	for by, sel in email_selectors:
		try:
			email_el = driver.find_element(by, sel)
			break
		except NoSuchElementException:
			continue

	for by, sel in password_selectors:
		try:
			pwd_el = driver.find_element(by, sel)
			break
		except NoSuchElementException:
			continue

	if not email_el or not pwd_el:
		print("Could not find email/password input fields with common selectors.")
		return False

	# Fill
	if email:
		email_el.clear()
		email_el.send_keys(email)
	else:
		print("Email is empty; leaving field for manual input in browser.")

	if pwd:
		pwd_el.clear()
		pwd_el.send_keys(pwd)
	else:
		print("Password is empty; leaving field for manual input in browser.")

	# Try to submit the form: common approaches
	submit_candidates = [
		(By.CSS_SELECTOR, "button[type='submit']"),
		(By.XPATH, "//button[contains(., 'Login') or contains(., 'Log in') or contains(., 'Sign In') ]"),
		(By.XPATH, "//input[@type='submit']"),
	]
	for by, sel in submit_candidates:
		try:
			btn = driver.find_element(by, sel)
			btn.click()
			print("Clicked submit button.")
			return True
		except NoSuchElementException:
			continue
		except ElementClickInterceptedException:
			try:
				driver.execute_script("arguments[0].click();", btn)
				return True
			except Exception:
				pass

	# As fallback, try to submit the enclosing form via JavaScript
	try:
		driver.execute_script("(function(){let e=document.querySelector('input[type=password]'); if(e){ let f=e.form; if(f) f.submit();}})();")
		print("Submitted form via JavaScript fallback.")
		return True
	except Exception:
		print("Failed to submit the form automatically.")
		return False


def wait_for_dashboard(driver: webdriver.Chrome, timeout: int = EXPLICIT_WAIT) -> bool:
	wait = WebDriverWait(driver, timeout)
	indicators = [
		(By.LINK_TEXT, "Logout"),
		(By.PARTIAL_LINK_TEXT, "Logout"),
		(By.XPATH, "//a[contains(., 'Logout') or contains(., 'Sign Out') or contains(., 'Log out')]") ,
		(By.XPATH, "//h1[contains(., 'Dashboard') or contains(., 'dashboard') or contains(., 'Welcome')]")
	]
	try:
		for by, sel in indicators:
			try:
				wait.until(EC.presence_of_element_located((by, sel)))
				print("Detected dashboard indicator on page.")
				return True
			except TimeoutException:
				continue

		# As last resort, wait for URL change away from register/login
		current = driver.current_url
		try:
			wait.until(lambda d: d.current_url != current)
			print("URL changed after login; assuming dashboard loaded.")
			return True
		except TimeoutException:
			print("Timed out waiting for dashboard indicators or URL change.")
			return False

	except Exception as ex:
		print(f"Error while waiting for dashboard: {ex}")
		return False


def main() -> None:
	email, pwd = get_credentials()

	driver = create_driver()
	print(f"Opening {SCHOLAR_URL} ...")
	driver.get(SCHOLAR_URL)

	# If the register page shows and there is a login link, click it
	try_click_login_link(driver)

	submitted = find_and_fill_credentials(driver, email, pwd)
	if not submitted:
		print("Form not submitted automatically. Please complete login manually in the browser.")

	print("Waiting for dashboard/login success...")
	ok = wait_for_dashboard(driver, timeout=EXPLICIT_WAIT)
	if ok:
		print("Login appears successful. Browser session will remain open until you type 'exit' or press Ctrl+C.")
	else:
		print("Login may have failed or requires manual steps. The browser remains open for manual interaction.")

	try:
		# Keep session open until user indicates to exit
		while True:
			user = input("Type 'exit' and press Enter to close the session (or press Ctrl+C): ").strip().lower()
			if user == "exit":
				break
			else:
				print("Session still running. Type 'exit' to close.")
	except KeyboardInterrupt:
		print("\nReceived interrupt; closing session.")
	finally:
		try:
			driver.quit()
			print("Browser closed. Bye.")
		except Exception:
			print("Could not close browser cleanly. You may need to close it manually.")


if __name__ == "__main__":
	main()

