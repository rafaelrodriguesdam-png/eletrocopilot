# Specification - implement-ruleset-manifest-and-fingerprints

## Current Behavior

`POLICY_VERSION` identifies the residential policy broadly. Calculation
Ledgers contain formulas and references, while the Streamlit input signature
only controls UI freshness. No immutable ruleset content hash, engine build,
calculation fingerprint or report byte hash exists.

## Expected Behavior

The project exposes pure, immutable provenance companions. A canonical
effective residential payload is hashed with SHA-256. Calculation fingerprints
combine classified technical inputs, ruleset identity, engine identity and
explicit parameters. Existing runtime flows remain unchanged.

## Acceptance Criteria

- [x] Generic canonicalization uses UTF-8, sorted keys and compact JSON.
- [x] Safe equivalent Decimals share fixed representation without float.
- [x] Signed zero becomes `0`; safe negatives remain supported.
- [x] Float, non-finite Decimal and unsafe numeric values are rejected.
- [x] Boolean and integer values remain distinct.
- [x] Mappings require string keys; unordered sets are deterministic.
- [x] Technically meaningful sequences preserve order.
- [x] No RFC 8785 or Unicode-normalization claim is made.
- [x] Ruleset, engine and fingerprint models are immutable and validated.
- [x] The manifest contains only the nine approved initial fields.
- [x] The initial manifest status is `draft`.
- [x] The ruleset hash excludes both its own digest and manifest status.
- [x] No public mutable payload singleton can diverge from the manifest hash.
- [x] Fresh inspection payloads cannot mutate the private canonical snapshot.
- [x] The residential payload covers implemented behavior through apparent
  current and excludes conductor selection.
- [x] Apparent-current policy records circuit, unanimous associated-load and
  project voltage precedence plus unresolved/divergent errors.
- [x] Engine version comes from the existing package source.
- [x] Engine build is `engineering-core-1`.
- [x] Calculation digest is absent from its own payload.
- [x] Project metadata, UUIDs, timestamps and rendered outputs are excluded.
- [x] Environment and load order remain technical in version 1.
- [x] Byte-exact report hashing is isolated from current reports.
- [x] Policy parameters, formulas and references are checked against existing
  contracts and Ledgers inside their correct capability sections.
- [x] All eight Fase 23G cases keep their existing expected results and receive
  stable fingerprint regression digests.
- [x] Ruleset ID/version, project schema, calculation scope and engine ID
  participate in fingerprints; ruleset status does not.
- [x] JSON 1.0 and protected runtime layers remain unchanged.
- [x] Complete quality gates pass.
- [x] Human review approves the implementation before commit.

## States

- Ruleset manifest starts as `draft`.
- Human review does not automatically promote it.
- `internally_reviewed`, `approved_for_use` and `retired` remain explicit
  future lifecycle transitions.

## Errors

Unsupported types, floats, unsafe numbers, invalid hashes, invalid algorithms
and digest mismatches fail with classified provenance or canonicalization
errors. External mutation is limited to fresh inspection copies and cannot
change the private snapshot. No invalid provenance is silently accepted.

## Compatibility

This is additive companion functionality. It does not alter Calculation
Ledger, result models, JSON 1.0, Streamlit state, CSV, snapshots or rendered
reports.

## Non-Functional Requirements

- Deterministic output across processes for the same supported payload.
- No timestamps, Git commands, host or local paths in runtime provenance.
- No new dependency.
- No protected normative content.
- Clear warning that hashes do not certify correctness or compliance.
