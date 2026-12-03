# Research & Architectural Decisions: 010-erg-fixes

**Feature**: [spec.md](spec.md) | **Date**: 2026-12-02

## 1. Erg Primary Highlight Priority (`FR-001`)
- **Decision**: Update `_format_primary_metric` in `src/api/workouts.py` so both `indoor_row` and `erg_bike` prioritize `avg_power_watts` (W) and `avg_heart_rate` (bpm) ahead of split or distance.
- **Rationale**: Currently `indoor_row` short-circuits on `avg_split_sec_per_500m` and `erg_bike` shows `{watts}W · {km} km` without HR. Prioritizing `{watts}W · {hr} bpm` surfaces the two metrics the athlete cares about most at a glance.

## 2. Modality-Specific Cadence Labels (`FR-002`, `FR-003`)
- **Decision**: Keep the database column `avg_cadence_spm` unchanged (no schema migration), and map the UI/display unit dynamically by `discipline`:
  - `indoor_row` → `SPM` (`strokes/min`)
  - `erg_bike` → `RPM` (`rotations/min`)
- **Rationale**: Avoids a destructive/unnecessary column rename migration while fixing every user-facing label in `WorkoutDetailTelemetry` summary cards, Chart.js cadence axis/tooltip, and the interval splits table.

## 3. Exposing Power & Cadence in `WorkoutDetailTelemetry`
- **Decision**: Add `avg_power_watts: float | None = None` and `avg_cadence_spm: float | None = None` to `WorkoutDetailTelemetry` (`src/schemas/workout.py`) and populate them in `AnalyticsService.get_workout_detail_telemetry()` (`src/services/analytics_service.py`).
- **Rationale**: `renderSessionSummaryAndZones()` in `dashboard.js` consumes `WorkoutDetailTelemetry`; adding these two fields lets the detail summary cards display Avg Power (W) and Cadence (SPM or RPM) directly alongside Heart Rate.
