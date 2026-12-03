# Feature Specification: Erg Power & Heart Rate Focus with Modality-Specific Cadence Labels

**Feature Branch**: `010-erg-fixes`

**Created**: 2026-12-02

**Status**: Draft

**Input**: User description: "when I use the erg, (bike or row), I care most about power output (watts) and heartrate. Keep strokes per minute but only for rowing. When biking, I should see rotations per minute instead of strokes per minute."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Power Output & Heart Rate Highlighting for Erg Sessions (Priority: P1)

As an athlete reviewing my indoor rowing and BikeErg sessions on the Dashboard, I want power output (watts) and heart rate to be the primary metrics highlighted in the workout list and detail summary so I can immediately evaluate my erg effort without having to dig for watts.

**Why this priority**: Power output (watts) and heart rate are the athlete's primary training intensity indicators on both Concept2 RowErg and BikeErg sessions.

**Independent Test**: View indoor rowing and BikeErg sessions in the Cardio workout list and open each session's detail view; verify average power (W) and heart rate (bpm) are prominently displayed in the workout highlight and summary cards.

**Acceptance Scenarios**:

1. **Given** an indoor rowing or BikeErg session with power output and heart rate data, **When** viewed in the Dashboard Cardio workouts table, **Then** the Key Highlight prominently displays power output (watts) alongside heart rate (when present), rather than burying watts behind pace or split.
2. **Given** an indoor rowing or BikeErg session without power output recorded, **When** viewed in the workout table or detail view, **Then** it falls back gracefully to heart rate or pace/split without displaying broken placeholders.

---

### User Story 2 - Modality-Specific Cadence: SPM for Rowing, RPM for Biking (Priority: P1)

As an athlete inspecting indoor rowing and BikeErg workouts (including summary stats and interval splits), I want cadence labeled as **strokes per minute (SPM)** exclusively for rowing sessions and **rotations per minute (RPM)** exclusively for BikeErg sessions so the terminology matches each ergometer accurately.

**Why this priority**: Displaying "strokes per minute" or "SPM" on a BikeErg workout is inaccurate and confusing; biking cadence is measured in rotations per minute (RPM).

**Independent Test**: Open a BikeErg session's detail view and splits table and verify every cadence label reads RPM / rotations per minute (never SPM / strokes per minute); open an indoor rowing session and verify every cadence label reads SPM / strokes per minute.

**Acceptance Scenarios**:

1. **Given** a BikeErg session with cadence data, **When** viewed in the detail summary, interval splits table, or interval charts, **Then** all cadence labels and units display **RPM** / **rotations per minute** instead of **SPM** / **strokes per minute**.
2. **Given** an indoor rowing session with cadence data, **When** viewed in the detail summary, interval splits table, or interval charts, **Then** all cadence labels and units display **SPM** / **strokes per minute**.
3. **Given** a BikeErg session with total strokes/revolutions or cadence imported from Concept2, **When** inspected or summarized, **Then** biking never displays rowing-specific "strokes" or "SPM" labels.

---

### Edge Cases

- **Erg session missing watts or missing heart rate**: If watts are absent, show heart rate (or fallback split/pace); if heart rate is absent (e.g., no chest strap), show watts without "None bpm".
- **Interval splits on BikeErg vs. RowErg**: Split rows and interval charts must use `RPM` for `erg_bike` and `SPM` for `indoor_row`, and prioritize watts + HR in the split summary.
- **Outdoor runs**: Outdoor running workouts must remain completely unaffected (pace and HR remain primary).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Erg sessions (both indoor rowing and BikeErg) MUST prioritize **power output (watts)** and **heart rate (bpm)** in workout list Key Highlights and detail summary cards.
- **FR-002**: Indoor rowing sessions MUST label cadence as **SPM** (strokes per minute) across workout summaries, interval splits, and charts.
- **FR-003**: BikeErg sessions MUST label cadence as **RPM** (rotations per minute) across workout summaries, interval splits, and charts—never showing "strokes per minute" or "SPM" for biking.
- **FR-004**: Any summary labels, tooltips, or AI/export text describing BikeErg cadence MUST use RPM rather than SPM, while preserving SPM for indoor rowing.

### Key Entities

- **Erg Workout Presentation**: Display formatting for `indoor_row` and `erg_bike` sessions emphasizing average power (watts) and heart rate (bpm), with modality-specific cadence labels (`SPM` vs. `RPM`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of BikeErg views (workout highlight, detail summary, splits table, interval charts) display `RPM` / rotations per minute and 0% display `SPM` / strokes per minute.
- **SC-002**: 100% of indoor rowing views retain `SPM` / strokes per minute.
- **SC-003**: 100% of erg sessions with recorded watts and heart rate display both watts and heart rate prominently in the Dashboard workout highlight and detail summary.

## Assumptions

- Underlying Concept2 `avg_cadence_spm` numeric column continues to store the numeric cadence value (strokes/min for row, revolutions/min for bike) without requiring a database schema migration.
