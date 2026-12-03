# Implementation Plan: Workout Replication with Selective Biometric Omission and Manual Notes

**Branch**: `009-remediation3` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary
Add workout replication across both Cardio and Lifting tabs on the Dashboard (`POST /api/v1/workouts/{workout_id}/replicate` + Replicate button & modal in `dashboard.html` / `dashboard.js`), supporting target date/time, editable title, granular biometric/telemetry omission checkboxes, optional GPS route retention, and manual notes.

## Technical Context
- **Backend**: FastAPI (`src/api/workouts.py`), Pydantic v2 (`src/schemas/workout.py`), SQLAlchemy 2.0 (`WorkoutSession`, `HeartRateSample`, `GPSRoutePoint`, `WorkoutSplit`, `StrengthSet`)
- **Frontend**: CSP-compliant Vanilla HTML/JS (`src/static/dashboard.html`, `src/static/js/dashboard.js`)
- **Testing**: `.venv/bin/pytest -W default -v`, `.venv/bin/ruff check src tests`, `.venv/bin/mypy src`

## Constitution Check
- **I. Self-Hosted Architecture & Data Sovereignty**: PASS (`provider="coach3_manual"`, `is_demo=False`, included in ZIP exports).
- **II. Modular Ingestion & Source Isolation**: PASS (never collides with Polar/Concept2 syncs).
- **IV. Unified Volume Modeling & Peak Performance Analytics**: PASS (replicated workouts use athlete `user.timezone` and canonical 1RM/volume rules).
- **Development Workflow & Quality Standards**: PASS (full `ruff`, `mypy`, `pytest` verification).

## Project Structure
- `specs/009-remediation3/`: `spec.md`, `checklists/requirements.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/api-009.yaml`, `quickstart.md`, and `tasks.md` (via `/speckit-tasks`).
- `src/schemas/workout.py`: `WorkoutReplicateRequest`
- `src/api/workouts.py`: `POST /api/v1/workouts/{workout_id}/replicate`
- `src/static/dashboard.html` & `src/static/js/dashboard.js`: Replicate button + modal
- `tests/integration/test_export_and_crud.py`: Replication integration tests
