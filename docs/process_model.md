# Software Process Model — Agile (Scrum-Lite)

## Selected Model: Agile (Scrum-Lite)
1. **Iterative Delivery:** Building one small module per sprint (Login -> Patients/Doctors -> Appointments -> Billing -> Selenium/CI) lets us run working software and tests after every step.
2. **Fast Feedback & Safe Changes:** Because requirements, UI forms, and test cases evolve as we learn new tools (like `flasgger` and Selenium), short iterations catch bugs early.
3. **Fits Small University Projects:** Scrum-lite keeps lightweight artifacts (a short backlog of 6 user stories, feature branches, and automated CI checks) without heavy enterprise paperwork.

## Why Waterfall Was Rejected
Waterfall freezes all requirements and design upfront and delays testing until the very end; if a design flaw (such as double-booking logic or payment gateway integration) appears late, fixing it is costly and leaves no working prototype until the final week.
