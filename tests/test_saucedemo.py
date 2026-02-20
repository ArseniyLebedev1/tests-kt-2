import os

import pytest
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.getenv("BASE_URL", "https://www.saucedemo.com/")
DEFAULT_USER = os.getenv("STANDARD_USER", "standard_user")
DEFAULT_PASSWORD = os.getenv("STANDARD_PASSWORD", "secret_sauce")


def create_driver():
    browser = os.getenv("BROWSER", "chrome").lower()
    headless = os.getenv("HEADLESS", "1") == "1"
    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
    else:
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(0)
    return driver


@pytest.fixture
def driver():
    driver = create_driver()
    driver.get(BASE_URL)
    yield driver
    driver.quit()


def wait(driver, seconds=10):
    return WebDriverWait(driver, seconds)


def login(driver, username, password):
    user_input = wait(driver).until(EC.visibility_of_element_located((By.ID, "user-name")))
    user_input.clear()
    user_input.send_keys(username)
    pass_input = driver.find_element(By.ID, "password")
    pass_input.clear()
    pass_input.send_keys(password)
    driver.find_element(By.ID, "login-button").click()


def assert_login_success(driver):
    wait(driver).until(EC.visibility_of_element_located((By.ID, "inventory_container")))


def get_error_text(driver):
    error = wait(driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']")))
    return error.text


def add_first_product_to_cart(driver):
    wait(driver).until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".inventory_item .btn_inventory"))).click()


def open_cart(driver):
    wait(driver).until(EC.element_to_be_clickable((By.CLASS_NAME, "shopping_cart_link"))).click()


def start_checkout(driver):
    wait(driver).until(EC.element_to_be_clickable((By.ID, "checkout"))).click()


def fill_checkout_info(driver, first, last, postal):
    wait(driver).until(EC.visibility_of_element_located((By.ID, "first-name"))).send_keys(first)
    driver.find_element(By.ID, "last-name").send_keys(last)
    driver.find_element(By.ID, "postal-code").send_keys(postal)
    driver.find_element(By.ID, "continue").click()


# 1. Positive: successful login

def test_login_success(driver):
    login(driver, DEFAULT_USER, DEFAULT_PASSWORD)
    assert_login_success(driver)


# 2. Negative: invalid password

def test_login_invalid_password(driver):
    login(driver, DEFAULT_USER, "wrong_password")
    text = get_error_text(driver)
    assert "Epic sadface" in text


# 3. Negative: empty login fields

def test_login_empty_fields(driver):
    driver.find_element(By.ID, "login-button").click()
    text = get_error_text(driver)
    assert "Epic sadface" in text


# 4. Positive: add item to cart

def test_add_to_cart(driver):
    login(driver, DEFAULT_USER, DEFAULT_PASSWORD)
    assert_login_success(driver)
    add_first_product_to_cart(driver)
    badge = wait(driver).until(EC.visibility_of_element_located((By.CLASS_NAME, "shopping_cart_badge")))
    assert badge.text == "1"


# 5. Positive: remove item from cart

def test_remove_from_cart(driver):
    login(driver, DEFAULT_USER, DEFAULT_PASSWORD)
    assert_login_success(driver)
    add_first_product_to_cart(driver)
    open_cart(driver)
    wait(driver).until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".cart_item .cart_button"))).click()

    # After removal, the cart badge may disappear. Ensure it is not visible.
    with pytest.raises(TimeoutException):
        wait(driver, seconds=3).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "shopping_cart_badge"))
        )


# 6. Negative: checkout with missing data

def test_checkout_missing_info(driver):
    login(driver, DEFAULT_USER, DEFAULT_PASSWORD)
    assert_login_success(driver)
    add_first_product_to_cart(driver)
    open_cart(driver)
    start_checkout(driver)
    driver.find_element(By.ID, "continue").click()
    text = get_error_text(driver)
    assert "Error" in text or "Epic sadface" in text


# 7. Boundary: minimal-length fields (1 char)

def test_checkout_minimal_fields(driver):
    login(driver, DEFAULT_USER, DEFAULT_PASSWORD)
    assert_login_success(driver)
    add_first_product_to_cart(driver)
    open_cart(driver)
    start_checkout(driver)
    fill_checkout_info(driver, "A", "B", "1")
    wait(driver).until(EC.visibility_of_element_located((By.ID, "checkout_summary_container")))


# 8. Boundary: long fields (50 chars)

def test_checkout_long_fields(driver):
    login(driver, DEFAULT_USER, DEFAULT_PASSWORD)
    assert_login_success(driver)
    add_first_product_to_cart(driver)
    open_cart(driver)
    start_checkout(driver)
    long_text = "A" * 50
    fill_checkout_info(driver, long_text, long_text, "9" * 10)
    wait(driver).until(EC.visibility_of_element_located((By.ID, "checkout_summary_container")))


# 9. Positive: complete checkout

def test_checkout_success(driver):
    login(driver, DEFAULT_USER, DEFAULT_PASSWORD)
    assert_login_success(driver)
    add_first_product_to_cart(driver)
    open_cart(driver)
    start_checkout(driver)
    fill_checkout_info(driver, "Ivan", "Petrov", "101000")
    wait(driver).until(EC.element_to_be_clickable((By.ID, "finish"))).click()
    header = wait(driver).until(EC.visibility_of_element_located((By.CLASS_NAME, "complete-header")))
    assert "THANK YOU" in header.text.upper()
