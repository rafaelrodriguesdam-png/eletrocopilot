# Specification — EC-01

## Acceptance Criteria
- R1: A valid plan with calculated two-phase currents and no calculated monophase circuit displays an informational notice without requesting a suggestion.
- R2: Existing current values, traceability, metrics, pending circuits, input results and saved plan remain available. Save/remove editor controls remain usable.
- R3: An expected suggestion failure displays a controlled notice. Unexpected suggestion preparation/presentation failures use the central safe error policy, with no raw exception, path or token in UI/logs.
- R4: Overview and circuits pages have regression coverage. Existing mixed-plan suggestion, confirmation, freshness and three-phase blocking behavior remain unchanged.

## Compatibility
No engine, JSON, schema or deterministic identity changes. No automatic connection of pending circuits. Availability uses only structural associations and IDs of already calculated circuits, never new electrical calculations.

## States and Errors
Absent plan: unchanged. Only two-phase calculated circuits: currents available, optional suggestion unavailable. Monophase eligible: existing suggestion flow. Suggestion failure: preserve current results and permit manual editing.
