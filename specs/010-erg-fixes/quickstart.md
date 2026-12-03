# Quickstart Validation Guide: 010-erg-fixes

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

## 1. Automated Verification
```bash
.venv/bin/ruff check src tests
.venv/bin/mypy src
.venv/bin/pytest -W default -v
```

## 2. Manual End-to-End Verification
1. Open `/dashboard` under the **Cardio** tab.
2. Verify `indoor_row` and `erg_bike` rows show **Watts (`W`) + Heart Rate (`bpm`)** in **Key Highlight**.
3. Expand a **BikeErg** (`erg_bike`) workout: confirm summary card, cadence chart axis/tooltip, and splits table show **RPM** (`rotations/min`) and **zero** occurrences of `SPM` or `strokes`.
4. Expand an **Indoor Row** (`indoor_row`) workout: confirm summary card, cadence chart axis/tooltip, and splits table show **SPM** (`strokes/min`).
