# Tasks - add-independent-reference-cases

- [x] Confirm branch, base and clean worktree.
- [x] Read governance, ADRs 0008/0009, phases 23D-23F and related OpenSpecs.
- [x] Inventory deterministic engines, policies, references, Ledgers and tests.
- [x] Select eight non-redundant cases with independent derivations.
- [x] Create deterministic JSON fixtures with fixed Decimal expectations.
- [x] Create a small test-only fixture validator.
- [x] Add regression executors against existing production engines.
- [x] Add stable Calculation Ledger assertions.
- [x] Add negative fixture-contract tests.
- [x] Remove Ledger tuple-index coupling and require a unique formula/rule match.
- [x] Observe the maximum-quantity policy boundary without deriving the expected
  arithmetic from the imported constant.
- [x] Document selection, rejection, derivation, review and update procedures.
- [x] Run focused tests and record duration.
- [x] Run Black, Ruff, MyPy and complete Pytest.
- [x] Run MkDocs strict and review Git diff and protected paths.
- [x] Obtain internal human review of all eight derivations before any Git write
  action.

## Future Tasks - Not Executed

- [ ] Decide separately whether cases should become
  `approved_as_project_reference_case`.
- [ ] Fase 23H: reuse eligible cases to test implemented fingerprint stability
  and differentiation.
- [ ] Add cases only when a new capability has an independently reviewable
  formula, parameters and reference.

## Stop Rule

Stop if a case requires new production behavior, unavailable normative data,
fixture generation from engine output, dependency changes, Git write actions or
deployment.
