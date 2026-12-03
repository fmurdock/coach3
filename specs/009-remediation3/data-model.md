# Data Model: 009-remediation3

**Feature**: [spec.md](spec.md) | **Date**: 2026-12-02

No database schema migrations are required. Existing `workout_sessions`, `heart_rate_samples`, `gps_route_points`, `workout_splits`, and `strength_sets` tables support all replication fields.

## Request Schema: `WorkoutReplicateRequest` (`src/schemas/workout.py`)
- `target_date: date` (required)
- `target_time: time | None = None` (optional; defaults to source workout's local time-of-day)
- `title: str | None = Field(default=None, min_length=1, max_length=255)`
- `user_notes: str | None = Field(default=None, max_length=10000)`
- `omit_heart_rate: bool = True`
- `omit_calories: bool = True`
- `omit_telemetry_metrics: bool = True`
- `keep_gps_route: bool = True`
