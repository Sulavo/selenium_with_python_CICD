from selenium.webdriver.common.by import By

from utils.wait_utils import wait_for_visible_element


class LoginPage:
    username_field = (By.ID, "user-name")
    password_field = (By.ID, "password")
    login_button = (By.ID, "login-button")
    error_message = (By.CSS_SELECTOR, "h3[data-test='error']")

    def __init__(self, driver):
        self.driver = driver

    def open(self, url):
        self.driver.get(url)

    def enter_username(self, username):
        self.driver.find_element(*self.username_field).send_keys(username)

    def enter_password(self, password):
        self.driver.find_element(*self.password_field).send_keys(password)

    def click_login(self):
        self.driver.find_element(*self.login_button).click()

    def get_error_message(self):
        message = wait_for_visible_element(self.driver, self.error_message)
        return message.text

    def is_login_form_displayed(self):
        return (
            self.driver.find_element(*self.username_field).is_displayed()
            and self.driver.find_element(*self.password_field).is_displayed()
            and self.driver.find_element(*self.login_button).is_displayed()
        )

    def get_password_field_type(self):
        return self.driver.find_element(*self.password_field).get_attribute("type")

    def has_error_style(self, field_locator):
        field = self.driver.find_element(*field_locator)
        return "input_error" in field.get_attribute("class")
