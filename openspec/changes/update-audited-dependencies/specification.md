# Specification — EC-02

## Acceptance Criteria
- D1: Resolve compatible versions addressing the audit's known advisories; do not bypass Streamlit's Pillow constraint or dependency resolution.
- D2: Update pyproject.toml and uv.lock together, raising the supported Streamlit minimum to the tested release and updating the pinned Black tool.
- D3: Frozen installation, dependency consistency, full existing tests, type checking, lint, formatting and strict docs build pass on Python 3.13.
- D4: Run pip-audit on resolved runtime and development exports, record remaining findings honestly and distinguish scanner limits from absence of known findings.
- D5: No engineering/application/schema changes or automatic production deployment. Validate EC-01 compatibility locally before recommending integration.

## Compatibility and Risks
A newer Streamlit may change widget/navigation/AppTest behavior. A newer formatter may flag formatting; do not introduce a broad unrelated reformat. Use the existing suite and targeted EC-01 combination tests to evaluate this risk.
