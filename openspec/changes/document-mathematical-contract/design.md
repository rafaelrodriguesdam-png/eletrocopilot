# Design - document-mathematical-contract

## Affected Files

Created:

- `docs/adrs/0008-politica-precisao-unidades-arredondamento.md`
- `docs/fase-23d.md`
- four OpenSpec files under `document-mathematical-contract`

Updated:

- `docs/adrs/index.md`
- `docs/index.md`
- `docs/roadmap.md`
- `mkdocs.yml`

## Documentation Flow

1. Inspect domain numeric types and input adapters.
2. Trace Decimal through DTOs, entities and deterministic calculations.
3. Separate discrete algorithm decisions from visual rounding.
4. Trace pre-presentation computational values into Ledger and presentation
   adapters.
5. Record current limitations before defining future obligations.
6. Publish the decision through the ADR index and phase documentation.

## Architecture

The ADR preserves the existing dependency direction. Decimal and unit
decisions belong to domain and engineering contracts; visual rounding and
float conversion remain adapter concerns. Normative rounding remains under a
versioned standards policy and cannot be inferred by presentation code.

## Key Distinctions

### Input safety is not calculation precision

Fase 23C bounds hostile or computationally unsafe inputs. ADR 0008 documents
how accepted values are represented and calculated; it does not reinterpret
the security envelope as an engineering rule.

### Computational result is not infinite mathematical exactness

The value before visual quantization may already reflect the active Decimal
context for non-terminating operations. Documentation uses precise wording to
avoid a false exactness claim.

### Current Ledger versus future contract

The existing Ledger stores inputs, formula and one result. The ADR requires a
future model to distinguish original, canonical, computational and displayed
values but does not claim those fields already exist.

## Alternatives Considered

- Add Pint now: rejected because current Value Objects cover the MVP and no
  concrete conversion problem justifies a dependency.
- Set a new global Decimal precision: rejected because it needs algorithm-level
  evidence and regression tests, outside a documentary phase.
- Round every result in the engine: rejected because it mixes presentation
  with calculation and could invent normative behavior.
- Treat float as canonical: rejected because binary floating point is not the
  established domain representation.

## Risks

- Future code may not follow a documentary contract without tests.
- The implicit Decimal context remains a technical debt.
- Direct `.valor` operations remain dependent on review and typed formulas.
- Current charts still need an explicit local float safety guard in a future
  implementation phase.

## Reversal Plan

Remove the ADR, phase page and OpenSpec folder, then revert only their entries
in the ADR index, documentation index, roadmap and MkDocs navigation. No data
or runtime migration is required.
