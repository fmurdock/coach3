# Research & Architectural Decisions: 009-remediation3

**Feature**: [spec.md](spec.md) | **Date**: 2026-12-02

## 1. Manual Provider & Unique External ID
- **Decision**: Persist replicated workouts with `provider="coach3_manual"` and `external_id=f"manual_rep_{uuid.uuid4().hex[:12]}"`.
- **Rationale**: Keeps replicated workouts isolated from Polar/Concept2 sync upserts (`uq_provider_external_id`), ensures `is_demo=False` so they are included in analytics and ZIP exports, and allows replicating the same source workout multiple times.

## 2. Granular Biometric & Telemetry Omission
- **Decision**: Support four independent boolean flags on `WorkoutReplicateRequest` (`omit_heart_rate=True`, `omit_calories=True`, `omit_telemetry_metrics=True`, `keep_gps_route=True`).
- **Rationale**: Matches the primary untracked-run workflow out of the box (keeping distance, duration, and GPS route while omitting HR, calories, and pace/power/cadence) while allowing full flexibility per workout.

## 3. Timezone & Timestamp Shifting
- **Decision**: Resolve `target_date` + (`target_time` or source workout's local time-of-day) in `ZoneInfo(user.timezone or "UTC")` to compute `start_time_utc`, and shift copied `GPSRoutePoint.timestamp_utc` / `HeartRateSample.timestamp_utc` to `new_start_time_utc + timedelta(seconds=elapsed_sec)`.
- **Rationale**: Ensures replicated workouts bucket into the exact chosen local calendar day/week and keeps telemetry timestamps internally consistent.
