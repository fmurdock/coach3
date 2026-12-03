# Implementation Plan: Erg Power & Heart Rate Focus with Modality-Specific Cadence Labels

**Branch**: `010-erg-fixes` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary
Prioritize power output (`W`) and heart rate (`bpm`) for both `indoor_row` and `erg_bike` sessions in the Dashboard workout list and detail summary cards, expose `avg_power_watts` and `avg_cadence_spm` on `WorkoutDetailTelemetry`, and render cadence as **SPM** (`strokes/min`) for rowing and **RPM** (`rotations/min`) for biking across summary cards, Chart.js axes/tooltips, and interval splits.

## Technical Context
- **Backend**: FastAPI (`src/api/workouts.py`), Pydantic v2 (`src/schemas/workout.py`), `AnalyticsService` (`src/services/analytics_service.py`)
- **Frontend**: Vanilla JS (`src/static/js/dashboard.js`) + Chart.js
- **Testing**: `.venv/bin/pytest -W default -v`, `.venv/bin/ruff check src tests`, `.venv/bin/mypy src`

## Constitution Check
- **II. Modular Ingestion & Source Isolation**: PASS (preserves Concept2 ingestion; display-layer normalization only).
- **IV. Unified Volume Modeling & Peak Performance Analytics**: PASS (surfaces watts, HR, and accurate modality cadence).
- **Development Workflow & Quality Standards**: PASS (unit + integration tests, `ruff`, `mypy`).

## Project Structure
- `src/api/workouts.py`: Update `_format_primary_metric()` for `indoor_row` and `erg_bike` to prioritize watts + HR.
- `src/schemas/workout.py`: Add `avg_power_watts` and `avg_cadence_spm` to `WorkoutDetailTelemetry`.
- `src/services/analytics_service.py`: Populate `avg_power_watts` and `avg_cadence_spm` in `get_workout_detail_telemetry()`.
- `src/static/js/dashboard.js`: Render Power (W), Heart Rate (bpm), and modality-aware Cadence (`SPM` vs `RPM`) in summary cards, timeline chart, and splits table.
- `tests/integration/test_dashboard_api.py` & `tests/unit/test_analytics_service.py`: Verify erg highlight formatting, `WorkoutDetailTelemetry` power/cadence fields, and fallback behavior.
