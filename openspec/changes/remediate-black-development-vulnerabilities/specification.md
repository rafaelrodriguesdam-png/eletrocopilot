# Specification - remediate-black-development-vulnerabilities

## Current Behavior

Black is declared as `black>=24.4,<26.0` and resolved as `25.12.0`. The Fase
22C.1 audit reports PYSEC-2026-2121 and PYSEC-2026-2120 for that version.

## Expected Behavior

Black is pinned to `26.3.1`, the lockfile resolves Black to `26.3.1`, no
unrelated package versions change, and the post-update audit no longer reports
the previous Black findings.

## Acceptance Criteria

- [x] Initial baseline passes before the update.
- [x] `pyproject.toml` pins Black to `26.3.1`.
- [x] `uv.lock` updates Black to `26.3.1`.
- [x] Pytest remains `8.4.2`.
- [x] Production dependencies remain unchanged.
- [x] No unrelated package version changes.
- [x] Environment sync uses the frozen lockfile.
- [x] Black check passes without formatting files.
- [x] Ruff passes.
- [x] MyPy passes.
- [x] Full Pytest suite passes.
- [x] Coverage run passes.
- [x] MkDocs strict passes.
- [x] Four dependency audit scans are executed after the update.
- [x] Previous Black findings are absent after the update.
- [x] Pytest finding remains open.
- [x] `SECURITY.md` remains uncreated.

## States

- Pre-update.
- Baseline passed.
- Black updated.
- Lockfile verified.
- Validations passed.
- DEP-001 corrected.

## Errors

If baseline fails, stop before updating Black.

If Black 26.3.1 requires formatting, do not format automatically and stop for
human review.

If unrelated packages are updated, stop and investigate before continuing.

## Compatibility

The update is compatible when all quality gates pass and no product behavior
files change.

## Non-Functional Requirements

- No source or test changes.
- No Git write action.
- No deploy.
- Evidence must be reproducible from logs in `work/security-audit/fase-22c2a1/`.
