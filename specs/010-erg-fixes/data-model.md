# Data Model: 010-erg-fixes

**Feature**: [spec.md](spec.md) | **Date**: 2026-12-02

No database schema migrations are required.

## Schema Additions: `WorkoutDetailTelemetry` (`src/schemas/workout.py`)
- `avg_power_watts: float | None = None`
- `avg_cadence_spm: float | None = None`

Populated from `WorkoutSession.avg_power_watts` and `WorkoutSession.avg_cadence_spm` in `AnalyticsService.get_workout_detail_telemetry()`.
