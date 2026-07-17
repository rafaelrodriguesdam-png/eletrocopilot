# Proposal - document-private-security-policy

## Problem

The Fase 22C.1 audit registered `OPS-GH-001`: the repository has no root
`SECURITY.md` and no formal private vulnerability reporting procedure.

General collaboration documentation and issue templates do not provide an
appropriate channel for confidential security details.

## Motivation

An academic private beta still needs a clear and honest process for receiving,
triaging and validating vulnerability reports. The process must reduce
accidental disclosure without inventing a contact channel, response deadline or
commercial commitment.

## Expected Result

A Portuguese root `SECURITY.md` defines supported versions, private reporting,
safe evidence, authorized testing boundaries, internal handling, coordinated
disclosure and project limitations. No product behavior changes.

This phase addresses `OPS-GH-001` through documentation. Integration of
`SECURITY.md` into `main` is the gate that makes the policy official.

## Scope

- Create the root security policy.
- Document the phase and its limitations.
- Create a dedicated OpenSpec change.
- Update documentation index, roadmap and MkDocs phase navigation.
- Preserve the existing technical security document.

## Out of Scope

- Source code, tests, dependencies, CI, workflows or deploy changes.
- Product calculations, Streamlit behavior, JSON, CSV or generated Markdown
  report changes.
- Remote security testing, denial-of-service, load testing, scanning or social
  engineering.
- Creating an e-mail address, form, account, SLA, bug bounty or legal safe
  harbor policy.
- Claiming complete security or complete NBR 5410 compliance.

## Risks

- Inventing a contact method that is not operational.
- Turning an academic process into an unintended commercial promise.
- Encouraging reports through public or broadly visible GitHub channels.
- Requesting sensitive evidence or real residential data.
- Treating documentation as proof that vulnerabilities do not exist.

## Required Approval

Human review is required before commit or integration. Any need to change
product, test, dependency, CI, GitHub configuration or deployment scope must
stop this phase for a separate approval.
