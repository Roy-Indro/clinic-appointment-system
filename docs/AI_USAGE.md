# AI Usage Disclosure (RUET CSE 3206)

This document transparently records how AI assistance was used during the development of the Clinic System.

| Area | How AI Assisted | How I Verified & Took Ownership |
| :--- | :--- | :--- |
| **Architecture & Folder Layout** | Proposed the 3-layer `routes -> services -> database` layout and modular Flask blueprints. | Reviewed every folder and traced request flow from HTML/API routes down to SQLite queries. |
| **Core Modules & Templates** | Drafted starter code for the 5 modules (Login, Patients, Doctors, Appointments, Billing) and minimal Jinja2 templates. | Ran the app locally on `http://127.0.0.1:5000`, manually tested each form and `/apidocs`, and checked edge cases like double booking. |
| **Design Patterns** | Helped structure `DiscountStrategy`, `PaymentMethodFactory`, and `FakePaymentGatewayAdapter` cleanly in `app/patterns/`. | Read all 3 files line-by-line and verified the Mermaid UML class diagram matches the actual classes and methods. |
| **Testing & CI** | Drafted `pytest` unit tests using `unittest.mock`, 3 headless Selenium E2E tests, and `.github/workflows/ci.yml`. | Executed `pytest --cov=app` and Selenium locally to confirm all tests pass and coverage exceeds 70%. |
| **Git & Final Writing** | Provided Git workflow command templates, report outline, and reflection skeleton. | Executed all Git commands, PRs, and merge conflict resolution myself; wrote `LEARNING_LOG.md` and the final reflection essay in my own words. |
