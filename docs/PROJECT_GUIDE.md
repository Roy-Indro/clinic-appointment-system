# Clinic System — Complete Software Engineering Guide (RUET CSE 3206)

This single guide summarizes the **5 core Software Engineering pillars** of the **Clinic System**, including **exact code locations** and **ready-to-run Windows commands** for your demo and viva.

---

## Quick Run & Test Commands (Windows PowerShell)

Run all commands inside `C:\Users\ACER\OneDrive\Desktop\Clinic system`:

```powershell
# 1. Start the Flask Web App locally (auto-creates & seeds clinic.db)
.\venv\Scripts\activate
python run.py
# Shortcut without activating venv:
.\venv\Scripts\python.exe run.py
```

- **Web App:** `http://127.0.0.1:5000`
  - **Admin:** `admin` / `admin123`
  - **Patient:** `patient` / `patient123`
  - **Doctor:** `doctor` / `doctor123`
- **Swagger UI (also linked in the Navbar):** `http://127.0.0.1:5000/apidocs`
- **Raw OpenAPI YAML Spec:** `http://127.0.0.1:5000/swagger.yml`

```powershell
# 2. Run Unit & Integration Tests with Coverage (33 tests, 91% coverage)
pytest tests/unit --cov=app --cov-report=term-missing -v

# 3. Run Headless Selenium E2E Tests (5 tests, auto-starts localhost Flask server)
pytest tests/e2e -v

# 4. Run All Automated Tests Together (38 tests)
pytest -v

# 5. Manually seed demo data (optional — already runs automatically on startup)
python seed.py
```

---

## 1. Process Model — Agile (Scrum-Lite)

### Why Agile (Scrum-Lite) Was Chosen
1. **Iterative Delivery:** Each sprint delivered one working vertical slice (Login → Patients & Doctors → Appointments → Billing & Patterns → Swagger YAML, Search & E2E Tests) so the app stayed runnable and testable at every milestone.
2. **Fast Feedback & Safe Evolution:** Requirements evolved cleanly (e.g., adding Doctor role login, patient search, and standalone `swagger.yml`) without breaking earlier modules.
3. **Lightweight Artifacts:** Fits a university team/individual project using 6 user stories, feature branches, automated tests, and CI instead of heavy enterprise paperwork.

### Why Waterfall Was Rejected
Waterfall freezes all requirements and design upfront and delays testing until the end. Any late bug in double-booking prevention or payment integration would be expensive to rework and leave no working build until final week.

### Architecture & Model Code Locations (`routes -> services -> database`)
| Layer | Purpose | Exact File Locations |
| :--- | :--- | :--- |
| **App Factory & Wiring** | Initializes Flask, SQLite, Swagger UI, DI services | `app/__init__.py`, `run.py`, `seed.py` |
| **Data Model (SQLite)** | Tables (`users`, `patients`, `doctors`, `appointments`, `bills`) + SQL CRUD | `app/database.py` |
| **Service Layer** | Business rules & validation (tested with mocks) | `app/services/auth_service.py`, `patient_service.py`, `doctor_service.py`, `appointment_service.py`, `billing_service.py` |
| **Route Layer** | HTML form handlers + Swagger-documented JSON API | `app/routes/auth_routes.py`, `patient_routes.py`, `doctor_routes.py`, `appointment_routes.py`, `billing_routes.py` |
| **Templates (UI)** | Polished Jinja2 HTML pages + Navbar Swagger UI link | `app/templates/base.html`, `login.html`, `dashboard.html`, `patients.html`, `doctors.html`, `appointments.html`, `billing.html` |
| **Process Docs** | Requirements, 6 user stories, Scrum-lite justification | `docs/process_model.md`, `docs/requirements.md`, `docs/ui_mockup.md` |

---

## 2. Design Patterns (3 GoF Patterns Across 3 Categories)

All 3 patterns work together inside the **Billing module** (`app/services/billing_service.py`).

### 2.1 Factory Pattern (Creational) — Payment Method Creator
- **Problem solved:** Centralizes creation of `CashPayment` and `CardPayment` objects so `BillingService` does not hardcode concrete payment constructors.
- **Code location:** `app/patterns/payment_factory.py` (`PaymentMethod`, `CashPayment`, `CardPayment`, `PaymentMethodFactory.create`) → called in `app/services/billing_service.py` (`BillingService.pay_bill`).
- **Rejected alternative:** Inline `if/elif` object construction inside `BillingService`, which tightly couples billing workflow to every concrete payment method.

### 2.2 Adapter Pattern (Structural) — External Payment Gateway Wrapper
- **Problem solved:** Translates our clean app call `charge(amount_taka, bill_id)` into the incompatible external SDK call `make_charge(cents, reference)` completely offline (no internet needed).
- **Code location:** `app/patterns/payment_adapter.py` (`PaymentGateway`, `FakeExternalGateway`, `FakePaymentGatewayAdapter`) → injected into `BillingService` in `app/__init__.py` and delegated to by `CardPayment`.
- **Rejected alternative:** Calling `FakeExternalGateway.make_charge()` directly inside `CardPayment`, which would break core billing code if we switch to Stripe/SSLCommerz later and make mocking harder.

### 2.3 Strategy Pattern (Behavioral) — Billing Discount Rules
- **Problem solved:** Encapsulates interchangeable discount rules (`none` 0%, `student` 15%, `senior` 20%) into small classes following the Open/Closed Principle.
- **Code location:** `app/patterns/discount_strategy.py` (`DiscountStrategy`, `NoDiscount`, `StudentDiscount`, `SeniorDiscount`, `get_discount_strategy`) → called in `app/services/billing_service.py` (`BillingService.create_bill`).
- **Rejected alternative:** Subclassing `BillingService` per discount type (causes class explosion when combined with multiple payment methods).

### UML Class Diagram
```mermaid
classDiagram
    class BillingService {
        -db
        -payment_gateway: PaymentGateway
        +create_bill(appointment_id, base_amount, discount_type)
        +pay_bill(bill_id, payment_method)
    }

    class DiscountStrategy {
        <<interface>>
        +apply(amount: float) float
    }
    class NoDiscount
    class StudentDiscount
    class SeniorDiscount

    class PaymentMethodFactory {
        +create(method_name: str, gateway: PaymentGateway)$ PaymentMethod
    }
    class PaymentMethod {
        <<interface>>
        +pay(amount: float, bill_id: int) dict
    }
    class CashPayment
    class CardPayment

    class PaymentGateway {
        <<interface>>
        +charge(amount_taka: float, bill_id: int) dict
    }
    class FakePaymentGatewayAdapter
    class FakeExternalGateway {
        +make_charge(cents: int, reference: str) dict
    }

    BillingService --> DiscountStrategy : Strategy
    DiscountStrategy <|.. NoDiscount
    DiscountStrategy <|.. StudentDiscount
    DiscountStrategy <|.. SeniorDiscount

    BillingService --> PaymentMethodFactory : Factory
    PaymentMethodFactory ..> PaymentMethod
    PaymentMethod <|.. CashPayment
    PaymentMethod <|.. CardPayment

    CardPayment --> PaymentGateway
    PaymentGateway <|.. FakePaymentGatewayAdapter : Adapter
    FakePaymentGatewayAdapter --> FakeExternalGateway : wraps
```
*Full pattern notes also live in `docs/patterns.md`.*

---

## 3. Version Control (Git & GitHub)

### Conventions Used
- **Branch naming:** `feature/<name>`, `test/<name>`, `docs/<name>`, `bugfix/<name>`
- **Commit messages:** Short, clean Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `merge:`)
- **Non-fast-forward merges (`--no-ff`) & Semantic Tags (`v1.0.0` → `v1.5.0`)** so GitHub's **Insights → Network** graph clearly shows every branch and release version.

### Repository Branches & Version History
| Tag | Branch | Commit Summary |
| :--- | :--- | :--- |
| `v1.0.0` | `main` | Initial 5-module Clinic System, 3 patterns, tests, and CI |
| `v1.1.0` | `feature/swagger-yaml-spec` | Added standalone `app/swagger.yml` and Swagger UI route |
| `v1.2.0` | `feature/patient-search` | Added patient search filter (`?q=...`) across all 3 layers |
| — | `test/unit-edge-cases` | Added `tests/unit/test_edge_cases.py` (91% coverage) |
| `v1.3.0` | `test/e2e-billing-flow` | Added `tests/e2e/test_billing_e2e.py` (Billing & Patient role E2E) |
| `v1.4.0` | `docs/update-test-and-swagger-docs` | Updated `docs/test_report.md` and `README.md` |
| `v1.5.0` | `feature/ui-polish-and-guide` | Polished UI, added Swagger UI navbar pill, created `docs/PROJECT_GUIDE.md` |

### Useful Git Commands for Demo
```powershell
git branch -a                           # Show all local & remote branches
git tag -l                              # Show version tags (v1.0.0 .. v1.5.0)
git log --oneline --graph --decorate    # Show visual branch & merge history
```
*PR & real merge conflict walkthrough steps are documented in `docs/git_workflow_exercises.md`.*

---

## 4. Testing Strategy & CI/CD

### Testing Pyramid Implemented
1. **Unit Tests with Mocking (`unittest.mock.MagicMock`):**
   - **Database mocked:** All service tests inject a `MagicMock` database object so business rules run in milliseconds without touching SQLite.
   - **Payment gateway mocked:** `tests/unit/test_billing.py` mocks both `FakeExternalGateway` and `PaymentGateway` to verify Taka-to-cents conversion, approved/declined card charges, and cash bypassing the gateway.
2. **Integration Tests (`Flask test_client` + temp SQLite DB):**
   - Verifies all HTML forms, JSON API endpoints, double-booking rejection, `/apidocs`, and `/swagger.yml`.
3. **End-to-End Browser Tests (Headless Selenium + Chrome):**
   - Automatically starts the Flask app on a free localhost port in a background thread and drives real browser clicks in headless Chrome.
4. **Continuous Integration (GitHub Actions):**
   - `.github/workflows/ci.yml` automatically installs dependencies, enforces `>= 70%` coverage with `pytest-cov`, and runs headless Selenium on every push and PR to `main`.

### Test File Locations & Coverage
| Test File | Scope |
| :--- | :--- |
| `tests/unit/test_auth.py` | Admin, Patient & Doctor login + mismatched role rejection (mocked DB) |
| `tests/unit/test_patients.py` | Patient add, validation, edit (mocked DB) |
| `tests/unit/test_doctors.py` | Doctor add, time-slot normalization, schedule updates (mocked DB) |
| `tests/unit/test_appointments.py` | Booking, **double-booking prevention**, unavailable slots, cancellation (mocked DB) |
| `tests/unit/test_billing.py` | Strategy discounts, Adapter translation, Factory creation, mocked DB & gateway |
| `tests/unit/test_routes_and_db.py` | Full HTML + JSON API + `/apidocs` integration flow |
| `tests/unit/test_edge_cases.py` | `/swagger.yml`, patient search, 400/404 API responses, invalid cash amount |
| `tests/e2e/test_selenium_flows.py` | 3 Selenium flows: Login → Book Appointment → Cancel Appointment |
| `tests/e2e/test_billing_e2e.py` | 2 Selenium flows: Student Discount + Card Payment → Patient Role Login |
| `.github/workflows/ci.yml` | Automated GitHub Actions workflow |

- **Current Result:** **33 unit/integration tests passed (91% coverage)** + **5 headless Selenium E2E tests passed** = **38/38 passing**. (Full table in `docs/test_report.md`.)

---

## 5. Self-Learned Tool: Swagger UI & OpenAPI YAML (`flasgger`)

### Why Swagger UI Over Postman?
- **Single Source of Truth:** The OpenAPI spec (`app/swagger.yml`) and endpoint YAML docstrings live inside the Git repo right next to the Flask routes—unlike Postman collections that sit separately and go stale.
- **Zero Extra Client Needed:** Anyone running `python run.py` immediately gets an interactive **"Try it out"** API playground at `/apidocs` (accessible directly from the **Swagger UI** button in the top navigation bar).
- **Open Industry Standard:** The OpenAPI 2.0 specification served at `/swagger.yml` can be shared, validated, or even imported into Postman later.

### Swagger Code Locations
| File | Role |
| :--- | :--- |
| `app/swagger.yml` | Standalone OpenAPI 2.0 YAML spec (info, tags, schemas for Login, Patient, Doctor, Appointment, Bill, Error) |
| `app/__init__.py` | Loads `app/swagger.yml` into `Swagger(app, template_file=...)` and exposes `GET /swagger.yml` |
| `app/routes/*.py` | Per-endpoint YAML docstrings for `/api/login`, `/api/patients`, `/api/doctors`, `/api/appointments`, `/api/bills` |
| `app/templates/base.html` | **Swagger UI** navbar pill (`id="nav-swagger"`) linking directly to `/apidocs` |
