# Test & Coverage Report — Clinic System

## 1. Unit & Integration Test Summary (`pytest-cov`)
Command executed:
```powershell
pytest tests/unit --cov=app --cov-report=term-missing -v
```

Result: **33 passed, 0 failed, 0 warnings** — **91% total coverage** (target: 70%+).

```text
Name                                  Stmts   Miss  Cover   Missing
-------------------------------------------------------------------
app\__init__.py                          37      0   100%
app\database.py                         103      0   100%
app\patterns\__init__.py                  0      0   100%
app\patterns\discount_strategy.py        20      0   100%
app\patterns\payment_adapter.py          20      0   100%
app\patterns\payment_factory.py          25      0   100%
app\routes\__init__.py                   11      0   100%
app\routes\appointment_routes.py         48     10    79%   37-38, 45-50, 64, 116
app\routes\auth_routes.py                39      4    90%   23-25, 39
app\routes\billing_routes.py             52      9    83%   30-31, 47-48, 63, 158-161
app\routes\doctor_routes.py              47     10    79%   29-30, 37-45, 147-148
app\routes\patient_routes.py             49     10    80%   30-31, 38-48, 163-164
app\services\__init__.py                  0      0   100%
app\services\appointment_service.py      30      3    90%   28, 33, 37
app\services\auth_service.py             16      0   100%
app\services\billing_service.py          32      0   100%
app\services\doctor_service.py           32      2    94%   18, 32
app\services\patient_service.py          35      4    89%   21, 42, 44, 46
-------------------------------------------------------------------
TOTAL                                   596     52    91%
```

### Mocking Strategy Verified
- **Database Mocked:** All 5 service test suites (`tests/unit/test_auth.py`, `test_patients.py`, `test_doctors.py`, `test_appointments.py`, `test_billing.py`, `test_edge_cases.py`) inject `unittest.mock.MagicMock` for `db` so business logic is verified without touching SQLite.
- **Payment Gateway Mocked:** `tests/unit/test_billing.py` mocks both `FakeExternalGateway` (verifying Taka -> cents conversion in the Adapter) and `PaymentGateway` (verifying `BillingService.pay_bill` handles approved and declined card payments, and skips the gateway for cash payments).

---

## 2. End-to-End Selenium Tests (Headless Chrome)
Command executed:
```powershell
pytest tests/e2e -v
```

Result: **5 passed, 0 failed** (Flask server auto-started locally on `127.0.0.1` with isolated temporary SQLite databases):
1. `test_1_selenium_login` — PASSED (Signs in at `/login` as `admin / admin123`, verifies Dashboard loads)
2. `test_2_selenium_book_appointment` — PASSED (Books an appointment on `/appointments`, verifies confirmation & table row)
3. `test_3_selenium_cancel_appointment` — PASSED (Clicks Cancel on the booked row, verifies status updates to `cancelled`)
4. `test_e2e_admin_create_and_pay_bill_with_card` — PASSED (Applies Student 15% discount Strategy and pays via local Card Gateway Adapter)
5. `test_e2e_patient_role_login_and_restricted_nav` — PASSED (Logs in with Patient role selector and verifies role-specific view)
