# Quickstart Validation Guide: 009-remediation3

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

## 1. Automated Verification
```bash
.venv/bin/ruff check src tests
.venv/bin/mypy src
.venv/bin/pytest -W default -v
```

## 2. Manual End-to-End Verification
1. Rebuild & restart `coach3-app`: `docker compose up --build -d app`.
2. Open `http://localhost:8000/dashboard`, click the **Replicate** button on a Polar run, pick today's date, keep the default biometric omissions checked and **Keep GPS Route** checked, add a manual note, and submit.
3. Confirm the new run appears under **Cardio** with the GPS route map, your manual note, and zero copied HR/calorie/pace data.
4. Click **Replicate** on a Lifting session and confirm all strength sets are copied to the selected date.
