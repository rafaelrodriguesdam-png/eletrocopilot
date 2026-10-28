# Design — EC-02

Use uv targeted package upgrades rather than a global lock refresh. Candidate resolver result: Streamlit 1.66.1, Pillow 13.0.0, AnyIO 4.15.1, certifi 2026.10.23, urllib3 2.8.0, MkDocs Material 9.8.0 and Black 26.10.1. The new Streamlit removes GitPython from the dependency graph. Set Streamlit >=1.66.1,<2.0 and retain other direct API constraints.

No requirements.txt is tracked; pyproject.toml and uv.lock remain the canonical manifests. Install into a separate environment and use frozen resolution throughout checks. Compare old/new lock packages to account for removals and additions. Audit both runtime and all dev dependencies. Keep scanner tooling outside project dependencies.

Reversal: revert these manifest changes together; no persisted-data migration.

## AppTest compatibility
Streamlit 1.65 changed AppTest form widgets to submit values only on form submission (official 2026 release notes, PR #16972). Existing helpers forced reruns after each field; on 1.66.1, 35 tests then discarded staged form values. Update only the three existing test helper locations: stage form fields without rerunning, retain immediate reruns for non-form widgets, and submit using existing button actions. Preserve every original assertion. Add an explicit regression for staged-versus-submitted form state. No production UI behavior changes are required.

Reference: https://docs.streamlit.io/develop/quick-reference/release-notes/2026 (Version 1.65.0).
