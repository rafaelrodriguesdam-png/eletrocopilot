# Tasks - appsec-beta-readonly

- [ ] Inventory inputs and outputs.
  - Files: Streamlit presentation, JSON, CSV and reports.
  - Criterion: all externally influenced surfaces listed.
  - Test: review checklist.
  - Risk: missing a newer field.
  - Completed when: inventory is reviewed.

- [ ] Review local-only abuse cases.
  - Files: tests and docs.
  - Criterion: no remote attack is performed.
  - Test: documented evidence.
  - Risk: confusing local reproduction with remote scanning.
  - Completed when: every check is read-only or local.

- [ ] Classify vectors.
  - Files: audit report.
  - Criterion: applicable, not applicable or needs review.
  - Test: human review.
  - Risk: false positives.
  - Completed when: every vector has a classification.

- [ ] Propose follow-up tests.
  - Files: future tests only after approval.
  - Criterion: each confirmed finding maps to a test.
  - Test: not run in this pilot.
  - Risk: changing behavior before approval.
  - Completed when: proposed tests are listed.

## Validation

- [ ] No remote attack.
- [ ] No automatic correction.
- [ ] Human review completed.

## Dependencies

Requires approval for the future AppSec audit phase.

## Stop Rule

Stop if the audit would require credentials, remote probing, destructive
payloads or access to tester data.
