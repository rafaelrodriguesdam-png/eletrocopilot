# Tasks — EC-03

- [x] Verify all 548 source files against current main.
- [x] Reproduce the defect on the current dependency set: perimeter 7.0000000000000001 -> 7.0; outlet minimum 3 -> 2. Existing edit-mode baseline: 6 passed.
- [x] Add failing regression coverage (P1–P4).
- [x] Implement unchanged-measurement preservation and the conditional editor notice.
- [x] Run focused and full tests (P1–P5).
- [x] Run Black, Ruff, MyPy, MkDocs strict and diff whitespace checks.
- [x] Prepare real diff, requirement/test mapping and limits for human review.
- [ ] Specific approval before branch/commit/publication; separate integration approval.

Stop when these criteria pass or an architectural scope change becomes necessary.

## Evidence
Original-source regression failed before the fix: both area and perimeter were rounded in the saved imported environment. Existing edit-mode baseline: 6 passed. Focused precision/edit/freshness tests: 37 passed. Final precision regression file: 18 passed. Full suite: 1459 passed, 24 skipped (XML report generated). Black: 244 files unchanged; Ruff passed; MyPy: 243 source files passed; MkDocs strict passed. No existing tests or assertions were weakened.

Mapping: P1/P2 -> 12 JSON import/edit/export/regeneration cases across overview/environments, both sides of the perimeter boundary, unchanged/name-only edits and preserved lighting. P3 -> 4 actual measurement-change cases plus 2 cancellation cases. P4 -> both paths in all 18 regressions and a conditional notice check. P5 -> existing edit/freshness tests and full quality checks.

Read-only git diff --no-index --check is used for changed/added files because this is an isolated source snapshot without Git metadata. No branch, commit, PR or deploy has occurred. Browser QA is pending after publication: import the regression fixture, rename/save, export and regenerate; confirm preserved measurements and count, then change one measurement and cancel an edit.
