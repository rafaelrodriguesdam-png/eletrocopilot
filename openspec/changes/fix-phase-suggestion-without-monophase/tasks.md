# Tasks — EC-01

- [x] Reproduce R1 with a failing AppTest before fixing application code.
- [x] Add availability handling and an isolated safe suggestion error boundary (R1–R3).
- [x] Run regression coverage on both pages and existing application flows (R2–R4).
- [x] Run Black, Ruff, MyPy, full pytest and strict MkDocs.
- [x] Inspect real diff and whitespace; produce requirement-to-test review evidence.
- [ ] Human review before branch/commit/publication; separate approval before integration.

Dependencies are a separate audit phase and do not enter this diff.

Stop when acceptance criteria pass or a technical scope change requires a decision.

## Evidence
Baseline: 3 focused tests passed. New regression failed first with the original EngineeringCalculationError before the application fix. New regression file: 14 passed (including rendering failures). Full isolated suite: 1440 passed, 24 skipped (XML report generated). Black: 242 files unchanged. Ruff passed. MyPy: 241 files passed. MkDocs strict passed.

Mapping: R1/R2 -> test_suggestion_unavailability_preserves_currents_and_editing (overview/circuits, calculated 10 A at 220 V, pending circuits, unchanged result and plan, usable removal). R3 -> test_suggestion_errors_are_contained_without_losing_plan (expected/unexpected, suggestion/view/render, both pages, safe logging). R4 -> existing current presentation and phase suggestion application flow tests, included in full suite.

Manual browser QA remains pending after publication; AppTest exercises both actual Streamlit page paths locally. No deployed code changed.

Combined dependency compatibility: 1441 passed, 24 skipped. Whitespace check passed on the exact changed/added files using read-only git diff --no-index --check. Publication and browser QA remain pending.
