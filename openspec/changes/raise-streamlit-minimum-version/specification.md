# Specification - raise-streamlit-minimum-version

## Current Behavior

The project declares `streamlit>=1.36,<2.0` and resolves Streamlit 1.59.0.

## Expected Behavior

The project declares `streamlit>=1.54.0,<2.0`, resolves the same Streamlit
1.59.0, preserves every package version and passes the complete baseline and
post-change gates.

## Acceptance Criteria

- [x] Initial branch, base commit and clean tree are confirmed.
- [x] Initial frozen lock check passes.
- [x] Baseline Black, Ruff and MyPy pass.
- [x] Baseline suite passes with 595 tests.
- [x] Baseline coverage remains 93%.
- [x] Baseline MkDocs strict build passes.
- [x] `pyproject.toml` declares `streamlit>=1.54.0,<2.0`.
- [x] `uv.lock` declares the same direct requirement.
- [x] Streamlit remains resolved at 1.59.0.
- [x] All 85 locked package entries preserve their versions.
- [x] No source, test or CI file changes.
- [x] All post-change quality gates pass.
- [ ] Human review approves the complete diff before commit.

## States

- Baseline confirmed.
- Minimum requirement changed.
- Lockfile metadata aligned.
- Package versions compared.
- Post-change validation passed.
- Human review pending.

## Errors

Stop if the baseline fails, if `uv lock` changes any package version, or if
compatibility requires source, test, CI or unrelated dependency changes.

## Compatibility

Compatibility is accepted only when the existing 595 tests and 93% coverage
pass without product or test changes.

## Non-Functional Requirements

- Use only `work/uv-runtime/Scripts/uv.exe`.
- Do not use dependency upgrade flags.
- Keep the change deterministic and reviewable.
- No Git write action or deploy.
