# Test & Coverage Report — Clinic System

## 1. Unit & Integration Test Summary (`pytest-cov`)
Command executed:
```powershell
pytest tests/unit --cov=app --cov-report=term-missing -v
```

Result: **28 passed, 0 failed, 0 warnings** — **88% total coverage** (target: 70%+).

```text
Name                                  Stmts   Miss  Cover   Missing
-------------------------------------------------------------------
app\__init__.py                          33      0   100%
app\database.py                          98      0   100%
app\patterns\__init__.py                  0      0   100%
app\patterns\discount_strategy.py        20      0   100%
app\patterns\payment_adapter.py          20      0   100%
app\patterns\payment_factory.py          25      1    96%   29
app\routes\__init__.py                   11      0   100%
app\routes\appointment_routes.py         48     12    75%   37-38, 45-50, 64, 116, 142-143
app\routes\auth_routes.py                39      4    90%   23-25, 39
app\routes\billing_routes.py             52     15    71%   30-31, 47-48, 63, 109-112, 156-161
app\routes\doctor_routes.py              47     14    70%   29-30, 37-45, 103-104, 145-148
app\routes\patient_routes.py             47     14    70%   29-30, 37-47, 105-106, 153-156
app\services\__init__.py                  0      0   100%
app\services\appointment_service.py      30      3    90%   28, 33, 37
app\services\auth_service.py             16      0   100%
app\services\billing_service.py          32      3    91%   31, 35, 61
app\services\doctor_service.py           32      2    94%   18, 32
app\services\patient_service.py          32      4    88%   18, 39, 41, 43
-------------------------------------------------------------------
TOTAL                                   582     72    88%
```

### Mocking Strategy Verified
- **Database Mocked:** All 5 service test suites (`tests/unit/test_auth.py`, `test_patients.py`, `test_doctors.py`, `test_appointments.py`, `test_billing.py`) inject `unittest.mock.MagicMock` for `db` so business logic is verified without touching SQLite.
- **Payment Gateway Mocked:** `tests/unit/test_billing.py` mocks both `FakeExternalGateway` (verifying Taka -> cents conversion in the Adapter) and `PaymentGateway` (verifying `BillingService.pay_bill` handles approved and declined card payments, and skips the gateway for cash payments).

---

## 2. End-to-End Selenium Tests (Headless Chrome)
Command executed:
```powershell
pytest tests/e2e -v
```

Result: **3 passed, 0 failed** (Flask server auto-started locally on `127.0.0.1` with an isolated temporary SQLite database):
1. `test_1_selenium_login` — PASSED (Signs in at `/login` as `admin / admin123`, verifies Dashboard loads)
2. `test_2_selenium_book_appointment` — PASSED (Books an appointment on `/appointments`, verifies confirmation & table row)
3. `test_3_selenium_cancel_appointment` — PASSED (Clicks Cancel on the booked row, verifies status updates to `cancelled`)
