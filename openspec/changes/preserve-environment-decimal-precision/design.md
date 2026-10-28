# Design — EC-03

Extend the existing presentation conversion helper with an optional original Decimal. When the submitted number equals the original float projection, return the original Decimal. Otherwise retain Decimal(str(value)). Only the environment area/perimeter controls pass this optional value; other callers retain their current behavior.

This is UI input preservation, not an electrical rule. The engine remains authoritative and unchanged. No new persisted field, migration or deterministic signature input is introduced. Existing signatures already include these measurements. Show a brief conditional caption for measurements whose Decimal value differs from their float projection.

Tests import JSON through the real Streamlit uploader, edit on both navigation paths, verify exact DTO/JSON round-trips and outlet boundary results, and exercise changed measurements and cancellation. All existing assertions remain intact.

Reversal: revert this isolated presentation/test change. No data migration is required. Do not round existing JSON data or retrofit unrelated numeric editors in this phase.
