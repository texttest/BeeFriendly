import os
import sys

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

driver = None

# Browser console entries at or above this level are written to stderr, so they make the test fail
SERIOUS_LOG_LEVELS = ("WARNING", "SEVERE")


def setup(url):
    global driver, orig_url
    orig_url = url

    delay = float(os.getenv("USECASE_REPLAY_DELAY", "0"))
    options = webdriver.ChromeOptions()
    if delay:
        options.add_argument("--start-maximized")
    else:
        options.add_argument("--headless=new")

    options.set_capability('goog:loggingPrefs', {'browser':'ALL'})
    driver = webdriver.Chrome(options=options)
    driver.get(url)
    print_html_page("start_page")


def print_html_page(page_name):
    html = driver.page_source
    with open(f"{page_name}.html", "w", encoding="utf-8") as f:
        f.write(html)


def wait_until(condition):
    try:
        return WebDriverWait(driver, 30).until(condition)
    except Exception as e:
        sys.stderr.write(f"Timed out {repr(driver)}\n")
        raise  # close() saves the page and quits the browser


def select_garden_size(size):
    garden_selector = Select(driver.find_element(By.ID, "select-garden-size"))
    garden_selector.select_by_visible_text(size)


def submit_garden_quizz():
    submit_button = driver.find_element(By.ID, "submit-garden-quizz")
    submit_button.click()


def select_flowers(flowers: list):
    for flower in flowers:
        checkbox_selector = driver.find_element(By.ID, f"label_{flower}")
        checkbox_selector.click()


def wait_for_garden_quizz_response():
    WebDriverWait(driver, 10).until_not(
        EC.text_to_be_present_in_element((By.ID, "garden_advice"), "Loading...")
    )


def enter_contact_details(name, email):
    name_field = driver.find_element(By.ID, "newsletter_name")
    name_field.send_keys(name)
    email_field = driver.find_element(By.ID, "newsletter_email")
    email_field.send_keys(email)

def submit_newsletter():
    submit_button = driver.find_element(By.ID, "newsletter_submit")
    submit_button.click()


def wait_for_newsletter_response():
    WebDriverWait(driver, 10).until_not(
        EC.text_to_be_present_in_element((By.ID, "newsletter_greeting"), "Loading...")
    )


def write_browser_console_problems():
    # Chrome only keeps the log because setup() asks for it with goog:loggingPrefs.
    # Timestamps are left out so the output is stable between runs.
    for entry in driver.get_log("browser"):
        if entry["level"] in SERIOUS_LOG_LEVELS:
            sys.stderr.write(f"Browser console {entry['level']}: {entry['message']}\n")


def close():
    global driver
    if driver is None:
        return  # Chrome never started, nothing to save or quit
    try:
        print_html_page("end_page")
    except Exception as e:
        sys.stderr.write(f"Could not save end_page: {e}\n")
    try:
        write_browser_console_problems()
    except Exception as e:
        sys.stderr.write(f"Could not fetch browser console log: {e}\n")
    finally:
        driver.quit()
        driver = None
