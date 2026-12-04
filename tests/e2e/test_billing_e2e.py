"""
End-to-End Selenium Tests for Billing (Strategy + Factory + Adapter)
and Role-Based Patient Login.
"""

import threading
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from werkzeug.serving import make_server

from app import create_app


@pytest.fixture(scope="module")
def billing_server_url(tmp_path_factory):
    db_path = str(tmp_path_factory.mktemp("e2e_billing") / "billing_clinic.db")
    app = create_app(db_path=db_path, auto_seed=True)
    server = make_server("127.0.0.1", 0, app)
    port = server.server_port

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{port}"

    server.shutdown()
    thread.join(timeout=5)


@pytest.fixture(scope="module")
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")

    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(5)
    yield browser
    browser.quit()


def test_e2e_admin_create_and_pay_bill_with_card(driver, billing_server_url):
    """Admin logs in, books an appointment, creates a student-discounted bill, and pays by Card."""
    driver.get(f"{billing_server_url}/login")
    Select(driver.find_element(By.ID, "role")).select_by_value("admin")
    driver.find_element(By.ID, "username").send_keys("admin")
    driver.find_element(By.ID, "password").send_keys("admin123")
    driver.find_element(By.ID, "login-btn").click()

    WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "dashboard-heading"))
    )

    # Book an appointment so a bill can be generated
    driver.get(f"{billing_server_url}/appointments")
    driver.find_element(By.ID, "book-btn").click()
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
    )

    # Create bill with Student (15%) discount: 1000 -> 850.00
    driver.get(f"{billing_server_url}/billing")
    Select(driver.find_element(By.ID, "discount_type")).select_by_value("student")
    driver.find_element(By.CSS_SELECTOR, "form[action='/billing/create'] button").click()
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
    )
    assert "850.00" in driver.page_source

    # Pay bill via Card (Local Fake Payment Gateway Adapter)
    pay_form = driver.find_element(By.CSS_SELECTOR, "form[action='/billing/1/pay']")
    Select(pay_form.find_element(By.NAME, "payment_method")).select_by_value("card")
    pay_form.find_element(By.TAG_NAME, "button").click()

    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
    )
    assert "EXT-BILL1" in driver.page_source
    assert "paid" in driver.page_source


def test_e2e_patient_role_login_and_restricted_nav(driver, billing_server_url):
    """Log out admin, log in as Patient role, and verify patient UI view."""
    driver.get(f"{billing_server_url}/logout")

    Select(driver.find_element(By.ID, "role")).select_by_value("patient")
    driver.find_element(By.ID, "username").send_keys("patient")
    driver.find_element(By.ID, "password").send_keys("patient123")
    driver.find_element(By.ID, "login-btn").click()

    WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "dashboard-heading"))
    )
    assert "Amina Rahman" in driver.page_source
    assert "patient" in driver.page_source
