from pages.login_page import LoginPage
from test_data.login_data import (
    INVALID_PASSWORD,
    INVALID_USERNAME,
    LOCKED_OUT_USERNAME,
    VALID_PASSWORD,
    VALID_USERNAME,
)
from utils.wait_utils import wait_for_url_contains

def test_login_form_is_displayed(login_page):
    assert login_page.is_login_form_displayed()

def test_password_is_masked(login_page):
    assert login_page.get_password_field_type() == "password"

def test_login_with_valid_credentials(driver, login_page):
    login_page.enter_username(VALID_USERNAME)
    login_page.enter_password(VALID_PASSWORD)
    login_page.click_login()

    wait_for_url_contains(driver, "inventory.html")
    assert "inventory.html" in driver.current_url

def test_login_with_locked_out_user(login_page):
    login_page.enter_username(LOCKED_OUT_USERNAME)
    login_page.enter_password(VALID_PASSWORD)
    login_page.click_login()

    assert "Sorry, this user has been locked out" in login_page.get_error_message()

def test_login_with_invalid_password(login_page):
    login_page.enter_username(VALID_USERNAME)
    login_page.enter_password(INVALID_PASSWORD)
    login_page.click_login()

    assert "Username and password do not match" in login_page.get_error_message()

def test_login_with_invalid_username(login_page):
    login_page.enter_username(INVALID_USERNAME)
    login_page.enter_password(VALID_PASSWORD)
    login_page.click_login()

    assert "Username and password do not match" in login_page.get_error_message()

def test_login_with_empty_fields_shows_error_styles(login_page):
    login_page.click_login()

    assert "Username is required" in login_page.get_error_message()
    assert login_page.has_error_style(LoginPage.username_field)
    assert login_page.has_error_style(LoginPage.password_field)


def test_login_with_empty_username(login_page):
    login_page.enter_password(VALID_PASSWORD)
    login_page.click_login()

    assert "Username is required" in login_page.get_error_message()


def test_login_with_empty_password(login_page):
    login_page.enter_username(VALID_USERNAME)
    login_page.click_login()

    assert "Password is required" in login_page.get_error_message()