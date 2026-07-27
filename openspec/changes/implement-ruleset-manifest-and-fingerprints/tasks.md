# Tasks - implement-ruleset-manifest-and-fingerprints

- [x] Confirm branch, base and clean worktree.
- [x] Read governance, ADR 0009, Fases 23F/23G and related OpenSpecs.
- [x] Inventory effective policies, formulas, references and operational limits.
- [x] Implement canonical format version 1 without float or Unicode normalization.
- [x] Implement immutable RulesetManifest, engine and fingerprint models.
- [x] Materialize the effective residential ruleset through apparent current.
- [x] Replace the public mutable payload singleton with private canonical bytes.
- [x] Move project extraction and fingerprint composition from Standards to
  Engineering.
- [x] Record the complete existing voltage-resolution behavior.
- [x] Exclude blocked conductor selection from the initial ruleset.
- [x] Extract current residential technical inputs without UI metadata.
- [x] Implement the isolated byte-exact report hash.
- [x] Add focused canonicalization, model, ruleset and file-hash tests.
- [x] Reuse all eight Fase 23G cases with fixed fingerprint digests.
- [x] Verify formulas and references in each correct capability section.
- [x] Cover status invariance and every required identity field.
- [x] Verify JSON 1.0 remains without provenance fields.
- [x] Document contracts, limitations and manual ENGINE_BUILD governance.
- [x] Run complete quality gates and record results.
- [x] Obtain human review before commit.

## Validation

- [x] Focused tests.
- [x] Black.
- [x] Ruff.
- [x] MyPy.
- [x] Full test suite after mandatory corrections: 916 passed.
- [x] MkDocs strict after mandatory corrections.
- [x] `git diff --check` after mandatory corrections.
- [x] Final status and diff review.

## Dependencies

This implementation depends on ADR 0009, the Decimal policy from Fase 23C, the
mathematical contract from ADR 0008 and the eight independent Fase 23G cases.

## Stop Rule

Stop on any need to change existing calculations, Ledgers, JSON, Streamlit,
CSV, reports, snapshots, dependencies, conductor selection, normative content,
Git history or deployment.
