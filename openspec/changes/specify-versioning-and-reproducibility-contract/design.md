# Design - specify-versioning-and-reproducibility-contract

## Affected Files

Created:

- `docs/adrs/0009-politica-versionamento-proveniencia-reprodutibilidade.md`
- `docs/fase-23f.md`
- four files in this OpenSpec change

Updated:

- `docs/adrs/index.md`
- `docs/index.md`
- `docs/roadmap.md`
- `mkdocs.yml`

## Evidence Flow

1. Inspect the public JSON boundary and its tests.
2. Classify current engineering, presentation, safety and normative policies.
3. Trace policy/reference metadata into Calculation Ledger and reports.
4. Distinguish the Streamlit freshness signature from reproducible identity.
5. Search for function, resource, manual and cross-session caches.
6. Record current gaps before deciding future contracts.
7. Define phased implementation without changing runtime behavior.

## Current Architecture

### JSON

`JsonProjectFileModel` and nested Pydantic models participate in the implemented
contract. Only schema version 1.0 is accepted. Extra fields and unknown versions
are rejected. The exporter emits Decimals as fixed-notation strings; the
importer also accepts safe JSON numbers and numeric strings, including safe
exponential strings. Quantity accepts only JSON integers, while optional load
voltage may be absent or null. No RFC 8785 canonicalization, JSON Schema
artifact, migration or original-file retention exists.

The complete executable contract also includes `BeforeValidator`,
`AfterValidator`, `model_validator` and validations around Pydantic. These
enforce numeric safety, positive values, temperature and quantity ranges,
non-blank names, at least one environment, load cardinality, byte size and
nesting depth.

### Rules

Normative parameters for lighting and TUG and logical circuit policy are
represented in `standards/nbr5410/residential.py`. Several formulas and
selection rules remain in engineering algorithms. `POLICY_VERSION` and
`StandardReference` provide partial provenance but not immutable rule content.

### Ledger

The Ledger records values, formulas, references, justifications, timestamps and
UUIDs. It does not record project schema, engine build, ruleset content hash or
calculation fingerprint.

### Freshness and cache

The Streamlit signature contains current user input and conductor criteria. It
controls whether session results are current but is not exported or persisted.
No `st.cache*`, `functools.cache`, `lru_cache` or custom engineering-result cache
was found in the repository patterns searched. `session_state` is per-session
state, not a reproducibility store. This conclusion does not cover browser,
platform or third-party library caches.

## Future Contract

### Ruleset payload

`RulesetManifest` is metadata around a canonical effective rule payload. It
declares `ruleset_payload_schema_version`, `content_hash_algorithm: sha256` and
the hexadecimal `content_hash`. The payload, not only the manifest, is hashed.
Protected source documents are never embedded. A versioned serializer must
define ordering, Decimal representation, enum representation and included rule
components.

### Calculation payload

The calculation fingerprint representation declares
`fingerprint_schema_version`, `fingerprint_algorithm: sha256` and
`fingerprint_digest`. Its payload includes project schema, canonical technical
inputs, ruleset identity/version/hash, engine version/build and explicit
parameters. Presentation/session metadata and technically irrelevant order are
excluded.

### Report bytes

The report file hash is computed after final rendering over exact bytes. It is
expected to change with byte-level formatting or metadata even when the logical
calculation is unchanged.

### Decimal identity

Future fingerprint canonicalization uses fixed notation, strips insignificant
fractional zeros and maps signed zero to `0`, after existing numeric safety
validation. The current JSON 1.0 representation remains untouched.

### JSON Schema

Pydantic remains the primary executable model. The future
`project-1.0.schema.json` represents the canonical exporter output, while
additional importer forms are documented and tested separately. A direct
`JsonProjectFileModel.model_json_schema()` call may omit constraints expressed
by custom validators or surrounding flow, so schema customization may be
required.

Fase 23I must test that every exported document validates, every schema-valid
document imports, representable custom constraints appear in the schema,
schema/model/import drift is detected, permissive importer forms have separate
tests and unknown versions remain rejected. Supported migrations preserve the
original input and produce a new document.

## Reproducibility Invalidation

A change in technical input, project schema, engine build, ruleset version,
ruleset content hash or explicit parameter invalidates a reusable calculation.
A new calculation is explicit; old provenance is not rewritten.

Date, local path, host, Streamlit theme and session metadata do not invalidate
the logical calculation. They may change report bytes only when rendered into
the file.

## Alternatives Considered

- Reuse `StreamlitProjectInputSignature`: rejected because it is a UI freshness
  structure and lacks engine/ruleset provenance.
- Hash `POLICY_VERSION`: rejected because a label does not identify content.
- Hash the source PDF: rejected due to licensing, scope and mismatch with the
  effective parametrized data.
- Use report bytes as calculation identity: rejected because formatting is not
  mathematical provenance.
- Hand-maintain JSON Schema: rejected due to contract drift.
- Add cache now: rejected because reproducibility must be specified first.

## Future Implementation Split

- 23G: independent cases for inputs, formulas, expected results, Ledgers,
  references and selected boundaries; they do not validate fingerprints yet.
- 23H: RulesetManifest and fingerprints, reusing Fase 23G cases.
- 23I: public JSON Schema and supported compatibility/migration.
- 23J: “Revisar projeto” screen.
- 24A: power-supply system and available phases.
- 24B: circuit connection and phase selection.
- 24C: current according to connection type.
- 24D: manual phase balancing.
- 24E: deterministic balancing suggestion.

## Reversal Plan

Remove ADR 0009, the phase page and this OpenSpec folder, then revert only their
entries in the ADR index, documentation index, roadmap and MkDocs navigation.
No runtime or data migration is required.
