# Design - implement-ruleset-manifest-and-fingerprints

## Affected Files

Created:

- `src/eletrocopilot/engineering/provenance/`
- `src/eletrocopilot/standards/nbr5410/ruleset_manifest.py`
- focused unit and reference-case tests
- `docs/fase-23h.md`
- this OpenSpec change

Updated:

- `docs/index.md`
- `docs/roadmap.md`
- `mkdocs.yml`

## Flow

```text
effective residential policies and formula contracts
  -> build_residential_ruleset_payload()
  -> canonical JSON bytes
  -> private immutable bytes snapshot
  -> SHA-256
  -> RulesetManifest(status=draft)

Projeto
  -> engineering/provenance/residential.py
  -> residential technical-input extraction
  -> technical inputs + ruleset + engine + explicit parameters
  -> canonical JSON bytes
  -> SHA-256
  -> CalculationFingerprint companion

exact report bytes
  -> SHA-256
  -> report_file_hash
```

## Data and States

The manifest stores identity and a digest, not a mutable payload. Its hash is
calculated from a private immutable bytes snapshot. Each public inspection call
builds a new independent dictionary, so external mutation cannot make the
manifest diverge.

`CalculationFingerprint` deep-freezes technical inputs and explicit parameters.
Its `payload()` excludes `fingerprint_digest` and includes only the approved
logical identity fields.

The ruleset state starts at `draft`. No runtime state, persistence or lifecycle
promotion is introduced.

## Architecture

Canonicalization, models and hashing remain generic in `engineering`.
Residential policy knowledge is isolated in `standards/nbr5410`. Project input
extraction and fingerprint composition live in
`engineering/provenance/residential.py`, which imports Domain entities, engine
provenance and the Standards manifest. Standards does not import engine
identity, calculation fingerprints or their constructor. Existing engineering
algorithms continue to consume their current policies and do not depend on the
new provenance package.

The residential adapter intentionally classifies domain entity fields:

- project name and descriptions are human metadata and excluded;
- entity UUIDs and timestamps are excluded;
- environment/load names remain association identifiers;
- environment/load list order remains technical in version 1;
- physical values and classifications are included.

Neither the generic package nor the standards materialization imports
Presentation or Infrastructure.

The apparent-current section records the existing voltage resolution:
circuit voltage first, then unanimous declared voltages from associated loads,
then project voltage. Missing resolution and divergent declared load voltages
are explicit errors in the payload.

## Canonical Format

The format normalizes supported structures before `json.dumps`. Decimal values
become fixed strings with insignificant fractional zeroes removed. Floats are
rejected. Sets are sorted by their normalized JSON representation, while lists
and tuples preserve order.

Unicode is encoded as UTF-8 but not normalized. This limitation is explicit and
versioned. The format is not RFC 8785.

## Alternatives Considered

- Hash only manifest metadata: rejected because it omits effective rules.
- Reuse Streamlit freshness signature: rejected because it is a UI contract.
- Include conductor policy: rejected because it is blocked and absent from the
  eight reference cases.
- Read Git commit at runtime: rejected because provenance must not depend on
  repository availability.
- Integrate immediately into Ledger/JSON/reports: rejected to preserve current
  contracts and snapshots.
- Add a units library: rejected because Value Objects already express current
  units and no new dependency is required.

## Risks

- Formula strings are materialized separately from algorithm source. Tests bind
  them to reviewed Ledger contracts, but future changes still require review.
- Current technical ordering is behavior-dependent and may need a new payload
  schema if circuit identity changes.
- Lack of Unicode normalization can differentiate visually similar text.
- Dynamic engine changes require deliberate `ENGINE_BUILD` governance.

## Regression Evidence

The corrected residential content hash is
`cf6dec3473c29a56d5055e0dc585c05deb889f29cd11484e33fc6668a468d53f`.

The eight corrected fingerprints, in fixture order, are:

```text
dddeceb2a9d9040f078746983d640447dd377c3dbee3d6e39fde46a2dc7310a0
f36fd2e1ac0df8d37de9c2d2ddd3aa2095e2ca24734ef5db547c2ce3fec281df
a64e12287b380f42ad10212a89d54865e95089eacc9d704f1178eb24030d7536
3e9b211e9027175e3eb11679064f7aaab12cb83bcdd90309982874cd3fccc161
6daee7c00b2accfa7618342bd0cfc8d164328df5c557425515a12524427689eb
e0e598688205a622a12bcf540e5cf2f483bf75f12cd28395e64b5f15745ec13b
ab6720ae9a72cfba5ad4035cedfaf28ce32a83a0f556880a16c18a0971fd7c6d
145f599d1f7bb47d915b14f6e99566253cfd1079963380d5f6dda5b0029deab4
```

Formula and reference assertions resolve each case and Ledger expectation to a
specific payload section. Presence in an unrelated capability does not pass.

## Reversal Plan

Remove the new provenance package, residential ruleset manifest, focused tests,
phase documentation and OpenSpec folder, then revert only the Fase 23H entries
in the documentation index, roadmap and MkDocs navigation. Existing product
contracts require no data migration because they were not changed.
