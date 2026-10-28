# Design — EC-01

Inspect the saved associations and IDs of already calculated circuits before requesting the optional monophase suggestion. If none is eligible, render an informational notice and return the current result. Keep suggestion calculation, view construction and rendering within a separate error boundary. Expected EngineeringCalculationError receives a generic controlled notice; other Exceptions use a dedicated SUGGEST_PHASE_BALANCE central policy entry. Streamlit rerun control flow is not intercepted.

Affected files: streamlit/app.py, presentation/error_handling.py and regression tests. The engineering layer remains authoritative and unchanged. No new input or persisted state is introduced.

Risk: a suggestion failure must never discard a valid current result. Test this on both navigation paths, including removal of the saved plan after the notice. Existing engine and application tests cover mixed fixed circuits and application semantics.

Reversal: revert this isolated change; no data migration is needed.
