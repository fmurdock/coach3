---
description: "Dependency-ordered implementation tasks for 009-remediation3 (workout replication with selective biometric omission and manual notes)"
---

# Tasks: Workout Replication with Selective Biometric Omission and Manual Notes

**Input**: Design documents from `/specs/009-remediation3/`  
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/api-009.yaml](contracts/api-009.yaml), [quickstart.md](quickstart.md)

**Tests**: Included for both User Story 1 (Cardio replication + biometric omissions) and User Story 2 (Lifting replication), plus `ruff`, `mypy`, `pytest`, and Docker verification in the Polish phase.

**Organization**: Tasks are grouped by user story (`US1`–`US2`) in priority order (`P1 → P2`).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story mapping (`[US1]`–`[US2]`) — omitted in Setup and Polish phases
- Exact repository file paths are included in every task

---

## Phase 1: Setup

**Purpose**: Verify baseline tests and lint before making edits.

- [X] T001 Verify baseline `.venv/bin/pytest -W default -q` and `.venv/bin/ruff check src tests` pass on `009-remediation3` in `tests/`

---

## Phase 2: User Story 1 - Replicate a Cardio Workout Without Biometrics (Priority: P1) 🎯 MVP

**Goal**: Enable replicating any Cardio workout on the Dashboard with target date/time, editable title, manual notes, and individual toggles to omit Heart Rate & Zones, omit Calories, omit Pace/Power/Cadence, and keep the GPS Route.

**Independent Test**: Click Replicate on an existing outdoor run with HR and GPS data, submit with today's date, default biometric omissions checked, Keep GPS Route checked, and a manual note; verify the new workout is created with `provider="coach3_manual"`, copied GPS route shifted to the new date, saved `user_notes`, and zero HR/calorie/pace data.

### Tests for User Story 1

- [X] T002 [US1] Add integration tests for `POST /api/v1/workouts/{workout_id}/replicate` covering Cardio replication with default omissions (`omit_heart_rate=True`, `omit_calories=True`, `omit_telemetry_metrics=True`, `keep_gps_route=True`), custom uncheck combinations, timezone date/time resolution, and `404` on missing source workout in `tests/integration/test_export_and_crud.py`

### Implementation for User Story 1

- [X] T003 [P] [US1] Add `WorkoutReplicateRequest` (`target_date`, optional `target_time`, `title` max 255, `user_notes` max 10000, `omit_heart_rate=True`, `omit_calories=True`, `omit_telemetry_metrics=True`, `keep_gps_route=True`) in `src/schemas/workout.py`
- [X] T004 [US1] Implement `POST /api/v1/workouts/{workout_id}/replicate` (`status_code=201`, `response_model=WorkoutSessionDetailResponse`) resolving `start_time_utc` in `ZoneInfo(user.timezone or "UTC")`, assigning `provider="coach3_manual"` and `external_id=f"manual_rep_{uuid.uuid4().hex[:12]}"`, and conditionally copying `HeartRateSample`, `GPSRoutePoint` (with shifted `timestamp_utc`), and `WorkoutSplit` rows in `src/api/workouts.py`
- [X] T005 [P] [US1] Add the `#replicate-modal` dialog (date, time, title, Cardio biometric checkboxes `#rep-omit-hr`, `#rep-omit-cal`, `#rep-omit-metrics`, `#rep-keep-gps`, and manual notes textarea `#rep-notes`) and modal CSS in `src/static/dashboard.html`
- [X] T006 [US1] Add the Replicate button next to `Inspect ▾` on each workout row, pre-fill the modal with today's date, source local time, source title, and default checkboxes, and submit `POST /api/v1/workouts/{id}/replicate` with toast feedback and `loadDashboardData()` refresh in `src/static/js/dashboard.js`

**Checkpoint**: User Story 1 is complete and independently verifiable — Cardio replication works end-to-end.

---

## Phase 3: User Story 2 - Replicate a Lifting Session (Priority: P2)

**Goal**: Support replicating Lifting (`strength`) sessions with date/time, editable title, and manual notes, hiding Cardio-only biometric checkboxes and copying all `StrengthSet` rows cleanly to the new date.

**Independent Test**: Click Replicate on an existing Lifting session, submit with a new date and manual note, and verify all `StrengthSet` rows are copied with fresh UUIDs and reflected in Lifting volume and PRs.

### Tests for User Story 2

- [X] T007 [US2] Add integration test for replicating a `strength` workout verifying all `StrengthSet` rows are copied to the new date with distinct `idempotency_key`/`submission_key` values and appear in `/api/v1/workouts` and analytics in `tests/integration/test_export_and_crud.py`

### Implementation for User Story 2

- [X] T008 [US2] Extend `POST /api/v1/workouts/{workout_id}/replicate` to copy all `StrengthSet` rows (preserving exercise, `set_index`, reps, weight, unit, bodyweight/added load, RPE, warmup flag, rest, and updating `completed_at` and unique keys) when `source.discipline == "strength"` in `src/api/workouts.py`
- [X] T009 [US2] Hide `#rep-cardio-options` when opening `#replicate-modal` for a `strength` workout in `src/static/js/dashboard.js`

**Checkpoint**: User Story 2 is complete and independently verifiable — both Cardio and Lifting replication work cleanly.

---

## Phase 4: Polish & Final Verification

**Purpose**: Static analysis, type checking, full test suite, and live container rebuild.

- [X] T010 Run `.venv/bin/ruff check src tests` and `.venv/bin/mypy src` and resolve any lint, security (`S`), or type findings
- [X] T011 Run `.venv/bin/pytest -W default -v` confirming all unit and integration tests pass with zero deprecation warnings
- [ ] T012 Rebuild and start `docker compose up --build -d app` and verify `/health` and `quickstart.md` scenarios on `http://localhost:8000/dashboard`

---

## Dependencies & Execution Order

- **Phase 1 (Setup)**: Start immediately.
- **Phase 2 (`US1` — P1)**: Depends on Phase 1 (`T003` and `T005` can run in parallel; `T004` depends on `T003`; `T006` depends on `T004` & `T005`).
- **Phase 3 (`US2` — P2)**: Extends `T004` (`src/api/workouts.py`) and `T006` (`src/static/js/dashboard.js`).
- **Phase 4 (Polish)**: Depends on `US1` and `US2` completion.
