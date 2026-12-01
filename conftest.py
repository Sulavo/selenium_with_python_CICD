import os

import pytest
from selenium import webdriver

from config import BASE_URL
from pages.login_page import LoginPage


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()

    if os.getenv("HEADLESS", "").lower() == "true":
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")

    browser = webdriver.Chrome(options=options)
    browser.maximize_window()

    yield browser

    browser.quit()


@pytest.fixture
def login_page(driver):
    page = LoginPage(driver)
    page.open(BASE_URL)
    return page