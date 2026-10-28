# Tasks — EC-02

- [x] Inspect compatible release metadata and run targeted uv resolution (D1).
- [x] Update the Streamlit floor and pinned Black tool (D2).
- [x] Frozen install and dependency consistency (D3).
- [x] Full pytest, Black, Ruff, MyPy and MkDocs strict (D3).
- [x] Fresh pip-audit runtime/development scan (D4).
- [x] EC-01 combination regression check and real-diff review (D5).
- [ ] Human approval before branch, commit and publication; separate integration approval.

Stop on unsupported compatibility or an architectural scope expansion.

## Evidence
Frozen Python 3.13 install passed. uv pip check: all 70 installed packages compatible. Full suite: 1427 passed, 24 skipped (includes one new form submission regression). Black: 242 files unchanged. Ruff passed. MyPy: 241 source files passed. MkDocs strict passed.

Initial candidate exposed 35 failures caused by the changed AppTest form submission contract. Existing assertions were retained; only form-interaction helpers were adapted, and a submission regression added. Focused editing/TUE/suggestion application: 22 passed.

pip-audit on frozen exports: runtime 38 packages checked, 0 known findings; all dependencies 69 packages checked, 0 known findings. This is a known-advisory scan, not proof of absence of vulnerabilities. The resolver enforces dependencies; --no-deps in the scanner prevents re-resolution of the pinned export and does not bypass installation compatibility.

Combined EC-01/EC-02 verification: 1441 passed, 24 skipped. No production deployment or remote QA performed for this change. Dependency updates do not correct other audit findings.

Mapping: D1/D2 -> pyproject/uv.lock real diff and frozen resolver; D3 -> full tests and quality logs; D4 -> runtime/all pip-audit JSON; D5 -> combined suite and zero production source modifications in this diff.

Whitespace check passed on the exact changed/added files using read-only git diff --no-index --check.
