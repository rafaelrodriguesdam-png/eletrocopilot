# Specification - specify-versioning-and-reproducibility-contract

## Current Behavior

- JSON version 1.0 rejects extra fields and unknown versions and has no public
  schema or migration.
- The exporter deterministically emits fixed-notation Decimal strings; the
  importer accepts additional safe numeric forms. RFC 8785 is not implemented.
- The executable import contract includes custom Pydantic and surrounding-flow
  validation not guaranteed to appear in `model_json_schema()`.
- Rules are partly policy objects and partly engineering code.
- `POLICY_VERSION` and Ledger references provide partial provenance.
- Streamlit uses an input signature only for session result freshness.
- No calculation/report hash or ruleset manifest exists.
- No calculation cache exists.

## Expected Behavior

Documentation accurately separates implemented behavior from future contracts.
ADR 0009 defines versioning, provenance, canonical identity, report integrity,
JSON Schema evolution, cache principles and future Ledger fields without any
runtime change.

## Acceptance Criteria

- [x] Branch starts from updated clean `main` and `origin/main`.
- [x] JSON models, version, fields, serialization and tests are inventoried.
- [x] Canonical exporter output is distinguished from compatible importer forms.
- [x] Required, optional and forbidden-extra behavior is documented.
- [x] Unknown versions and absence of migration are documented.
- [x] Current Decimal serialization behavior is demonstrated.
- [x] Rules are classified as computational, presentation, safety, normative,
  technical constants and provenance metadata.
- [x] Policy objects and code-embedded rules are distinguished.
- [x] Existing Ledger provenance and missing fields are separated.
- [x] Cache search patterns and the no-cache conclusion are recorded.
- [x] `session_state` is not represented as official cache or persistence.
- [x] Future `RulesetManifest` fields, constraints and statuses are specified,
  including payload schema version, hash algorithm and digest.
- [x] `content_hash` represents effective canonical rule content, not only the
  manifest or protected source material.
- [x] Calculation fingerprint participants, exclusions, algorithm and digest are
  specified.
- [x] Report file hash is distinguished from logical calculation identity.
- [x] Future Decimal canonicalization handles trailing zeros and signed zero.
- [x] Pydantic is the primary future JSON Schema source, with documented need
  for possible customization beyond direct `model_json_schema()` output.
- [x] `project-1.0.schema.json` is defined as the canonical exporter schema, with
  separate tests for additional importer forms.
- [x] Unknown versions, migration direction and original-file preservation are
  part of the future JSON contract.
- [x] Reproducibility matrix covers all requested changes.
- [x] ADR 0009 relates the new contract to ADR 0008.
- [x] Future phases 23G through 23J and 24A through 24E remain unimplemented.
- [x] Source, tests, dependencies, calculations, JSON and Ledger remain unchanged.
- [x] MkDocs strict and Git checks pass.
- [ ] Human review approves the documentation before commit.

## States

- Current behavior inventoried.
- Reproducibility contract documented in phase branch.
- Documentation validation passed.
- Human review pending.
- ADR official after integration into `main`.

## Errors

Stop if documentation requires source/test/dependency changes, invents
normative content, claims official validation, or presents a future contract as
implemented.

## Compatibility

The phase does not alter JSON 1.0, calculations, result freshness, report bytes,
Ledger structures or dependencies. No data migration occurs.

## Non-Functional Requirements

- Clear distinction between current, partial and future behavior.
- No complete NBR 5410 compliance claim.
- No protected normative content.
- Reviewable Markdown and strict MkDocs compatibility.
- No Git write action or deploy.
