---
description: "Dependency-ordered implementation tasks for 010-erg-fixes (erg power/HR focus and SPM/RPM cadence labels)"
---

# Tasks: Erg Power & Heart Rate Focus with Modality-Specific Cadence Labels

**Input**: Design documents from `/specs/010-erg-fixes/`  
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/api-010.yaml](contracts/api-010.yaml), [quickstart.md](quickstart.md)

**Tests**: Included for both User Story 1 (erg watts + HR highlights & detail fields) and User Story 2 (modality-specific cadence labels), plus `ruff`, `mypy`, and `pytest` verification.

**Organization**: Tasks are grouped by user story (`US1`–`US2`).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story mapping (`[US1]`–`[US2]`) — omitted in Setup and Polish phases
- Exact repository file paths are included in every task

---

## Phase 1: Setup

**Purpose**: Verify baseline tests and lint before making edits.

- [X] T001 Verify baseline `.venv/bin/pytest -W default -q` and `.venv/bin/ruff check src tests` pass on `010-erg-fixes` in `tests/`

---

## Phase 2: User Story 1 - Power Output & Heart Rate Highlighting for Erg Sessions (Priority: P1) 🎯 MVP

**Goal**: Prioritize power output (`W`) and heart rate (`bpm`) for `indoor_row` and `erg_bike` sessions in the Dashboard workout list Key Highlight and detail summary cards.

**Independent Test**: View `indoor_row` and `erg_bike` workouts in `/api/v1/workouts` and `/api/v1/workouts/{id}/detail` and verify watts + HR are prioritized in `primary_metric_label` and `avg_power_watts` is exposed in `WorkoutDetailTelemetry` and rendered in `renderSessionSummaryAndZones()`.

### Tests for User Story 1

- [X] T002 [P] [US1] Add integration tests for `_format_primary_metric` on `indoor_row` and `erg_bike` (watts + HR priority and fallbacks) and `avg_power_watts`/`avg_cadence_spm` in `WorkoutDetailTelemetry` in `tests/integration/test_dashboard_api.py`

### Implementation for User Story 1

- [X] T003 [P] [US1] Add `avg_power_watts: float | None = None` and `avg_cadence_spm: float | None = None` to `WorkoutDetailTelemetry` in `src/schemas/workout.py`
- [X] T004 [US1] Populate `avg_power_watts=w.avg_power_watts` and `avg_cadence_spm=w.avg_cadence_spm` in `AnalyticsService.get_workout_detail_telemetry()` in `src/services/analytics_service.py`
- [X] T005 [P] [US1] Update `_format_primary_metric()` for `indoor_row` and `erg_bike` to prioritize `avg_power_watts` (W) and `avg_heart_rate` (bpm) with clean fallbacks in `src/api/workouts.py`
- [X] T006 [US1] Display `Avg Power` (`W`) prominently alongside `Heart Rate` (`bpm`) in `renderSessionSummaryAndZones()` in `src/static/js/dashboard.js`

---

## Phase 3: User Story 2 - Modality-Specific Cadence: SPM for Rowing, RPM for Biking (Priority: P1)

**Goal**: Label cadence as **SPM** (`strokes/min`) exclusively for rowing (`indoor_row`) and **RPM** (`rotations/min`) exclusively for biking (`erg_bike`) across summary cards, Chart.js cadence axes/tooltips, and interval splits.

**Independent Test**: Open a BikeErg session and an Indoor Row session on `/dashboard` and verify all cadence labels, chart axes, tooltips, and split columns show `RPM` (`rotations/min`) for `erg_bike` and `SPM` (`strokes/min`) for `indoor_row`.

### Implementation for User Story 2

- [X] T007 [US2] Add a `cadenceUnitFor(discipline)` helper (`'RPM'` / `'rotations/min'` for `erg_bike`, `'SPM'` / `'strokes/min'` for `indoor_row`) and render the Cadence summary card in `renderSessionSummaryAndZones()` in `src/static/js/dashboard.js`
- [X] T008 [US2] Update `renderDetailTimelineChart()` (`ySPM` axis title, dataset label, and tooltip callback) and `renderSplitsTable()` (pass `data.discipline`, show `Cadence` column with `RPM` vs `SPM`, and `Power` + `Heart Rate`) in `src/static/js/dashboard.js`

---

## Phase 4: Polish & Final Verification

**Purpose**: Static analysis, type checking, and full test suite verification.

- [X] T009 Run `.venv/bin/ruff check src tests` and `.venv/bin/mypy src` and resolve any lint, security (`S`), or type findings
- [X] T010 Run `.venv/bin/pytest -W default -v` confirming all unit and integration tests pass with zero deprecation warnings
