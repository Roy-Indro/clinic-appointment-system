# Clinic System

A lightweight, well-commented university Software Engineering project (**RUET CSE 3206**) built with **Python, Flask, SQLite, Flasgger (Swagger/OpenAPI), pytest, unittest.mock, Selenium, and GitHub Actions**.

## Overview & 5 Modules
The codebase uses a simple 3-layer architecture (**`routes -> services -> database`**) so business rules are decoupled from web routes and SQLite queries:

1. **Login (`auth`)** — Admin, Patient, and Doctor authentication with hashed passwords (`werkzeug.security`) and role-aware navigation.
2. **Patients (`patients`)** — Add, view, search (`?q=...`), and edit patient records.
3. **Doctors (`doctors`)** — Add doctors, view profiles, and set comma-separated available time slots.
4. **Appointments (`appointments`)** — Book and cancel appointments with strict **double-booking prevention**.
5. **Billing (`billing`)** — Generate bills with discount rules and pay locally using Cash or a local Fake Payment Gateway (no internet required).

### Self-Learned Tool: Swagger / OpenAPI (`flasgger` + `app/swagger.yml`) vs. Postman
- Standalone OpenAPI YAML spec: [app/swagger.yml](app/swagger.yml) (also served live at **`http://127.0.0.1:5000/swagger.yml`**).
- Interactive Swagger UI: **`http://127.0.0.1:5000/apidocs`**.
- **Why Swagger over Postman here:** Documentation stays version-controlled directly beside route code (single source of truth), requires zero desktop app setup for examiners, and exports a standard OpenAPI YAML spec.

---

## How to Run Locally (Windows)
Everything runs 100% locally with **no paid services or cloud setup**. The SQLite database (`clinic.db`) is created and seeded automatically on first run with **1 admin (`admin`/`admin123`), 1 patient (`patient`/`patient123`), 1 doctor (`doctor`/`doctor123`), and 2 doctor schedules**.

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

- **Web App:** http://127.0.0.1:5000
- **Swagger UI:** http://127.0.0.1:5000/apidocs
- **Raw OpenAPI YAML:** http://127.0.0.1:5000/swagger.yml
- **Optional manual re-seed:** `python seed.py`

### Local Troubleshooting
1. **Port 5000 already in use (`Address already in use` / `WinError 10048`):**
   - Check what is using port 5000: `netstat -ano | findstr :5000`
   - Stop the conflicting process or change `port=5000` to `port=5001` in `run.py`.
2. **Missing packages (`ModuleNotFoundError: No module named 'flask'` or `'flasgger'`):**
   - Ensure your virtual environment is active (`(venv)` shows in your terminal prompt) and run `pip install -r requirements.txt`.
   - On Python 3.12+/3.13, ensure `setuptools` is installed (included in `requirements.txt`) because `flasgger` imports `pkg_resources`.
3. **Chrome / ChromeDriver issues during Selenium tests:**
   - Ensure Google Chrome is installed locally.
   - Selenium 4.20+ uses built-in **Selenium Manager** to match ChromeDriver automatically—avoid pinning an outdated manual `chromedriver.exe` in `PATH`.
   - If Chrome still fails to start in headless mode, update Chrome to the latest version and rerun `pytest tests/e2e -v`.

---

## Running Tests & Coverage
```powershell
# 1. Unit & integration tests with coverage summary (33 tests, 91% coverage)
pytest tests/unit --cov=app --cov-report=term-missing -v

# 2. Headless Selenium E2E tests (5 tests, auto-starts Flask on localhost)
pytest tests/e2e -v

# 3. Run all tests together (38 tests)
pytest -v
```
See the saved coverage report in [docs/test_report.md](docs/test_report.md).

---

## Design Patterns Used (3 Patterns)
All 3 patterns are cleanly applied in `app/patterns/` and documented with a Mermaid UML class diagram in [docs/patterns.md](docs/patterns.md):
- **Factory (Creational):** `PaymentMethodFactory` creates `CashPayment` or `CardPayment`.
- **Adapter (Structural):** `FakePaymentGatewayAdapter` wraps `FakeExternalGateway` (`make_charge(cents, ref)` -> `charge(amount_taka, bill_id)`).
- **Strategy (Behavioral):** `DiscountStrategy` switches between `NoDiscount` (0%), `StudentDiscount` (15%), and `SeniorDiscount` (20%).

---

## Documentation Index
- [docs/PROJECT_GUIDE.md](docs/PROJECT_GUIDE.md) — **All-in-one Viva Guide** (Process Model, Design Patterns, Version Control, Testing, Swagger UI, code locations & run commands)
- [docs/requirements.md](docs/requirements.md) — Functional/non-functional requirements & 6 user stories
- [docs/ui_mockup.md](docs/ui_mockup.md) — Simple ASCII UI mock-ups
- [docs/process_model.md](docs/process_model.md) — Agile (Scrum-lite) vs. Waterfall justification
- [docs/patterns.md](docs/patterns.md) — 3-line pattern explanations + Mermaid UML diagram
- [docs/test_report.md](docs/test_report.md) — `pytest-cov` test & coverage report
- [docs/git_workflow_exercises.md](docs/git_workflow_exercises.md) — Git commands, PR workflow, and real merge conflict exercise
- [docs/LEARNING_LOG.md](docs/LEARNING_LOG.md) — Personal learning log template
- [docs/AI_USAGE.md](docs/AI_USAGE.md) — Transparent AI usage disclosure

## AI Usage
AI assisted with initial boilerplate, test scaffolding, and documentation templates; all code was locally executed, tested, and verified. Full details are recorded in [docs/AI_USAGE.md](docs/AI_USAGE.md).
