"""
3 End-to-End Selenium Tests (Headless Chrome):
1. Login as demo admin
2. Book an appointment
3. Cancel the booked appointment

Automatically starts the Flask app on a free localhost port in a background
thread with an isolated temporary SQLite database.
"""

import threading
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from werkzeug.serving import make_server

from app import create_app


@pytest.fixture(scope="module")
def live_server_url(tmp_path_factory):
    """Start Flask locally on a free localhost port for Selenium tests."""
    db_path = str(tmp_path_factory.mktemp("e2e_db") / "selenium_clinic.db")
    app = create_app(db_path=db_path, auto_seed=True)
    server = make_server("127.0.0.1", 0, app)
    port = server.server_port

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{port}"

    server.shutdown()
    thread.join(timeout=5)


@pytest.fixture(scope="module")
def browser():
    """Launch headless Chrome (works locally on Windows and in GitHub Actions)."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()


def test_1_selenium_login(browser, live_server_url):
    """E2E Test 1: Open /login and sign in with seeded admin credentials."""
    browser.get(f"{live_server_url}/login")
    browser.find_element(By.ID, "username").send_keys("admin")
    browser.find_element(By.ID, "password").send_keys("admin123")
    browser.find_element(By.ID, "login-btn").click()

    heading = WebDriverWait(browser, 5).until(
        EC.visibility_of_element_located((By.ID, "dashboard-heading"))
    )
    assert heading.text == "Dashboard"
    assert "Clinic Admin" in browser.page_source


def test_2_selenium_book_appointment(browser, live_server_url):
    """E2E Test 2: Navigate to Appointments and book a new slot."""
    browser.get(f"{live_server_url}/appointments")

    date_input = browser.find_element(By.ID, "appointment_date")
    browser.execute_script("arguments[0].value = '2026-12-28';", date_input)

    slot_input = browser.find_element(By.ID, "time_slot")
    slot_input.clear()
    slot_input.send_keys("10:00")

    browser.find_element(By.ID, "book-btn").click()

    WebDriverWait(browser, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
    )
    assert "Appointment booked successfully" in browser.page_source
    assert "2026-12-28" in browser.page_source
    assert "booked" in browser.page_source


def test_3_selenium_cancel_appointment(browser, live_server_url):
    """E2E Test 3: Cancel the booked appointment and verify status changes."""
    browser.get(f"{live_server_url}/appointments")

    cancel_button = WebDriverWait(browser, 5).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".cancel-btn"))
    )
    cancel_button.click()

    WebDriverWait(browser, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
    )
    assert "Appointment cancelled successfully" in browser.page_source
    assert "cancelled" in browser.page_source
