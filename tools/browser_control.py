import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

driver = None

def start_browser():
    global driver
    driver = uc.Chrome(version_main=148)
    return "Browser opened"

def open_url(url):
    global driver
    if not driver:
        start_browser()
    if not url.startswith("http"):
        url = "https://" + url
    driver.get(url)
    return f"Opened {url}"

def google_search(query):
    global driver
    if not driver:
        start_browser()
    driver.get("https://www.google.com")
    time.sleep(2)
    search_box = driver.find_element(By.NAME, "q")
    search_box.send_keys(query)
    search_box.send_keys(Keys.RETURN)
    time.sleep(3)
    return f"Searched for {query}"

def get_page_text():
    global driver
    if not driver:
        return "No browser open"
    return driver.find_element(By.TAG_NAME, "body").text[:2000]

def click_element(text):
    global driver
    try:
        element = driver.find_element(By.LINK_TEXT, text)
        element.click()
        return f"Clicked {text}"
    except:
        return f"Could not find element: {text}"

def fill_input(placeholder, value):
    global driver
    try:
        field = driver.find_element(By.XPATH, f"//input[@placeholder='{placeholder}']")
        field.clear()
        field.send_keys(value)
        return f"Filled {placeholder} with {value}"
    except:
        return f"Could not find input: {placeholder}"

def scroll_page(direction="down"):
    global driver
    if direction == "down":
        driver.execute_script("window.scrollBy(0, 500)")
    else:
        driver.execute_script("window.scrollBy(0, -500)")
    return f"Scrolled {direction}"

def close_browser():
    global driver
    if driver:
        driver.quit()
        driver = None
    return "Browser closed"

def take_browser_screenshot(filename="browser_screenshot.png"):
    global driver
    driver.save_screenshot(filename)
    return f"Screenshot saved as {filename}"

