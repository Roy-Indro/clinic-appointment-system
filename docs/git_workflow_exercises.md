# Git Workflow & Viva Exercises (Run Yourself — Real History)

Follow these exact commands yourself on GitHub so your commit history, pull requests, and merge conflict resolution are 100% genuine.

---

## 1. Initial Setup & First Commit on `main`
```powershell
git init
git branch -M main
git add .
git commit -m "feat: initialize clinic appointment system with 5 modules and tests"
git remote add origin https://github.com/<YOUR-USERNAME>/<YOUR-REPO>.git
git push -u origin main
```

---

## 2. Exercise A — 1 Accepted Pull Request (`docs/add-viva-notes`)
Create a clean feature/docs branch, make a small helpful change, push, and merge via GitHub PR.
```powershell
git checkout -b docs/update-learning-log
# Edit docs/LEARNING_LOG.md (fill in Entry 1 & Entry 2 in your own words)
git add docs/LEARNING_LOG.md
git commit -m "docs: fill in initial architecture and swagger learning log entries"
git push -u origin docs/update-learning-log
```
On GitHub: Open a Pull Request -> Review the diff -> Approve / Merge PR into `main`. Then locally:
```powershell
git checkout main
git pull origin main
```

---

## 3. Exercise B — 1 Rejected / Revised Pull Request (`feature/discount-label`)
Demonstrates code review feedback and revising a PR before merging (or closing & opening a cleaner one).
```powershell
git checkout -b feature/student-discount-note
# Intentionally make an incomplete change, e.g., change a wording in app/templates/billing.html
git add app/templates/billing.html
git commit -m "feat: update billing page heading wording"
git push -u origin feature/student-discount-note
```
On GitHub:
1. Open a Pull Request and leave a review comment (e.g., *"Request changes: heading should clearly mention the 3 discount strategies and keep consistent style."*).
2. Either **close** that PR as rejected and open a clean replacement PR, **or** push a revision commit on the same branch:
```powershell
# Fix based on review comment
git add app/templates/billing.html
git commit -m "fix: revise billing heading per PR review feedback"
git push
```
3. Merge the revised PR and pull `main`.

---

## 4. Exercise C — 1 Safe, Real Merge Conflict (and Resolution Note)
Practice resolving a genuine conflict on a single line in `README.md` (safe because it won't break Python code).

**Step 1 — Edit a line on branch A (`bugfix/readme-title-a`):**
```powershell
git checkout main
git checkout -b bugfix/readme-title-a
# Edit Line 1 of README.md to: # Clinic System (RUET CSE 3206)
git add README.md
git commit -m "docs: add course code to README title"
git checkout main
git merge bugfix/readme-title-a
```

**Step 2 — Create branch B from the commit *before* the merge (`bugfix/readme-title-b`):**
```powershell
git checkout -b bugfix/readme-title-b HEAD~1
# Edit the SAME Line 1 of README.md to: # Clinic Appointment System — Local Flask App
git add README.md
git commit -m "docs: clarify local flask app in README title"
```

**Step 3 — Merge `main` into `bugfix/readme-title-b` to trigger a REAL conflict:**
```powershell
git merge main
```
Git will pause and report: `CONFLICT (content): Merge conflict in README.md`.

**Step 4 — Resolve the conflict cleanly:**
1. Open `README.md`, look for `<<<<<<<`, `=======`, and `>>>>>>>`.
2. Combine both ideas into one clean line:
   `# Clinic System (RUET CSE 3206 — Local Flask App)`
3. Save the file and finish the merge commit:
```powershell
git add README.md
git commit -m "fix: resolve merge conflict in README title"
git checkout main
git merge bugfix/readme-title-b
git push origin main
```
4. Record a 2-line note about this conflict inside `docs/LEARNING_LOG.md`!
