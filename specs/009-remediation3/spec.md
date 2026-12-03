# Feature Specification: Workout Replication with Selective Biometric Omission and Manual Notes

**Feature Branch**: `009-remediation3`

**Created**: 2026-12-02

**Status**: Draft

**Input**: User description: "Sometimes I go on runs and don't start a tracking session with polar or concept2. But since I usually run the same route, add the ability to replicate a workout. When I click that icon, I want to be prompted with the new date and given the option to omit any of the biometric data (such as heartrate), and to add manual notes for any differences."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Replicate a Cardio Workout Without Biometrics (Priority: P1)

As an athlete who ran or erged a familiar route without starting my Polar watch or Concept2 monitor, I want to click a replicate icon on a past workout, choose the new date (and optional time), keep the route/distance/duration, omit biometric data (such as heart rate, calories, and pace/power), and add manual notes describing any differences so my training volume stays accurate without fabricated biometrics.

**Why this priority**: This is the primary motivation for the feature—capturing untracked repeat workouts accurately while keeping physiological telemetry honest.

**Independent Test**: Click the replicate action on an existing outdoor run that has GPS and heart rate data, select today's date, keep the default biometric omissions checked and "Keep GPS Route" checked, enter a manual note, confirm, and verify the new workout appears under Cardio with the route and note intact and zero heart rate/calorie/pace data copied.

**Acceptance Scenarios**:

1. **Given** an existing Cardio workout on the Dashboard, **When** the athlete clicks its replicate icon, **Then** a prompt opens pre-filled with today's date, the original workout's local time of day, the original title, biometric omission options (Omit Heart Rate & Zones, Omit Calories, Omit Pace/Power/Cadence, Keep GPS Route) checked by default, and an empty Manual Notes field.
2. **Given** the athlete confirms replication with biometric omissions enabled and a manual note entered, **When** the new workout is saved, **Then** a new active workout appears on the chosen date with the copied duration, distance, GPS route (if kept), and manual note, and zero copied heart rate samples, zone durations, calories, or pace/power/cadence metrics.
3. **Given** the athlete unchecks one or more omission options (or unchecks Keep GPS Route), **When** the new workout is saved, **Then** only the selected data categories are copied or omitted accordingly.

---

### User Story 2 - Replicate a Lifting Session (Priority: P2)

As an athlete repeating a familiar strength workout, I want to click the replicate icon on a past Lifting session, pick a new date/time, edit the title or add manual notes, and copy all logged sets to the new date.

**Why this priority**: Extending replication to Lifting sessions avoids re-entering a full workout when repeating a standard routine.

**Independent Test**: Click the replicate icon on an existing Lifting session, pick a new date, enter a manual note, confirm, and verify all strength sets are copied to the new date and reflected in Lifting volume and PRs.

**Acceptance Scenarios**:

1. **Given** an existing Lifting workout on the Dashboard, **When** the athlete clicks its replicate icon, **Then** the prompt displays the date, time, editable title, and manual notes fields without Cardio-only biometric checkboxes.
2. **Given** the athlete confirms replication of a Lifting workout, **When** saved, **Then** a new Lifting session is created on the chosen date with all exercises, sets, reps, weights, RPE, and warmup flags copied cleanly.

---

### Edge Cases

- **Replicating a workout that has no GPS route**: Even if "Keep GPS Route" is checked, replicating a workout with zero route points succeeds cleanly without errors.
- **Timezone alignment**: Selecting a date and time must place the replicated workout on that exact calendar day in the athlete's configured local timezone.
- **Third-party sync isolation**: Replicated workouts must be stored as manual entries so future Polar or Concept2 syncs never overwrite or collide with them.
- **Replicating multiple times**: Replicating the same source workout on different dates (or twice on the same date) must create distinct, independent workout records.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every workout row on the Dashboard (both Cardio and Lifting) MUST provide a Replicate action button/icon.
- **FR-002**: Triggering Replicate MUST prompt the athlete for target date (defaulting to today), optional time of day (defaulting to the source workout's local time), editable title (defaulting to the source title), and manual notes.
- **FR-003**: For Cardio workouts, the prompt MUST provide individual options (defaulting to checked) to omit Heart Rate & Zones, omit Calories, omit Pace/Power/Cadence, and keep the GPS Route.
- **FR-004**: Replicating a Cardio workout MUST copy duration, distance, and elevation metrics, and conditionally copy or clear heart rate samples/aggregates/zones, calories, pace/power/cadence/splits, and GPS route points according to the athlete's selections.
- **FR-005**: Replicating a Lifting workout MUST copy all strength sets (exercise, set order, reps, weight, unit, bodyweight/added load, RPE, warmup flag, rest) to the target date/time.
- **FR-006**: Replicated workouts MUST be persisted as independent manual records in the athlete's configured timezone so they appear in Dashboard analytics, workout history, and exports without colliding with third-party syncs.

### Key Entities

- **Replicated Workout Session**: A newly created manual workout session derived from an existing workout, anchored to the athlete's chosen local date/time with selective biometric/telemetry copying and manual notes.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Athletes can replicate any past Cardio or Lifting workout to a new date in under 15 seconds from the Dashboard.
- **SC-002**: 100% of omitted biometric categories are absent/cleared on the replicated workout, while kept GPS routes and manual notes are preserved.
- **SC-003**: Replicated workouts appear immediately in the corresponding Dashboard tab (Cardio or Lifting) on the chosen local calendar date and survive subsequent third-party syncs untouched.

## Assumptions

- Source workouts remain unmodified when replicated.
- Defaulting biometric omissions to checked reflects the primary use case of logging an untracked repeat run without fabricating heart rate or pace data.
