# Proposal - specify-versioning-and-reproducibility-contract

## Problem

EletroCopilot has deterministic calculations, JSON format version 1.0, a broad
internal policy version, Ledger rule references and a Streamlit freshness
signature. These mechanisms do not yet identify the exact rule content, engine
build and canonical technical inputs that produced a result.

The project also has no public versioned JSON Schema, migration mechanism,
calculation fingerprint, report file hash or calculation cache policy.

## Motivation

Document the current state before implementing provenance features. A precise
contract reduces the risk of silently reusing results after rule changes,
confusing UI freshness with reproducibility, duplicating JSON contracts or
exposing licensed source material.

## Expected Result

ADR 0009 and the Fase 23F record define:

- future `RulesetManifest` semantics and lifecycle;
- self-describing ruleset and calculation hash fields;
- logical `calculation_fingerprint` participants and exclusions;
- byte-level `report_file_hash` semantics;
- future Decimal canonicalization for identity;
- distinction between deterministic exporter output and additional importer
  compatibility forms;
- Pydantic-led JSON Schema versioning, executable-contract limits and migration
  principles;
- cache invalidation and isolation principles;
- future Calculation Ledger provenance fields;
- a reproducibility matrix and phased implementation roadmap.

No product behavior changes.

## Scope

- Inspect JSON, rules, policies, references, Ledger, reports and cache usage.
- Create ADR 0009 and `docs/fase-23f.md`.
- Create this documentary OpenSpec change.
- Update ADR/phase discovery, roadmap and MkDocs navigation.
- Validate documentation and protected-path diffs.

## Out of Scope

- Implementing manifests, hashes, schemas, migrations or cache.
- Source code, tests, dependencies, CI or Streamlit changes.
- JSON 1.0, Ledger, calculation, Value Object or report changes.
- Copying, inferring or inventing normative content.
- Claiming official rule validation or complete NBR 5410 compliance.
- Commit, push, merge or deploy.

## Risks

- Describing the Streamlit freshness signature as a calculation fingerprint.
- Treating `POLICY_VERSION` as proof of exact rule content.
- Hashing only manifest metadata instead of effective rules.
- Conflating byte integrity with logical calculation identity.
- Maintaining Pydantic and JSON Schema as independent manual contracts.
- Treating a direct `model_json_schema()` result as the complete executable
  import contract.
- Calling the current exporter RFC 8785 canonicalization.
- Presenting future Ledger fields as already implemented.
- Including protected normative content in a manifest or hash payload.

## Required Approval

Human review must approve the inventory, ADR decisions, reproducibility matrix
and complete documentation diff before commit or integration.
