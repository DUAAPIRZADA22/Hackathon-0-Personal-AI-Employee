"""
Simple script to open Instagram in browser for login approval
"""
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

print("Opening Instagram in Chrome...")
print("Please login and complete any security challenges")
print("Username: codebyduaa")
print("Password: pirzada266")
print()

try:
    # Create Chrome options
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")

    # Create driver
    driver = webdriver.Chrome(options=options)

    # Open Instagram
    driver.get("https://www.instagram.com/accounts/login/")

    print("Chrome browser opened with Instagram login page!")
    print("Please complete the login and security challenge in the browser.")
    print()
    print("After you approve on your phone:")
    print("1. Complete login in browser")
    print("2. Press Ctrl+C here to close")

    # Keep browser open
    input("Press Enter when you're done...")

    driver.quit()
    print("Done!")

except Exception as e:
    print(f"Error: {e}")
    print("\nNote: Make sure Chrome browser is installed")
