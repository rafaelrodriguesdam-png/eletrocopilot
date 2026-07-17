# Specification - document-private-security-policy

## Current Behavior

The repository has technical security documentation but no root
`SECURITY.md`. There is no formal instruction preventing vulnerability details
from being sent through Issues, Pull Requests, Discussions or comments.

## Expected Behavior

The repository has a Portuguese security policy for the academic private MVP.
It supports only the latest `main` state and its corresponding private beta,
requires private reporting, forbids sensitive evidence and defines safe testing
and handling boundaries without promising deadlines or legal protection.

## Acceptance Criteria

- [x] Root `SECURITY.md` exists and is written in Portuguese.
- [x] The policy identifies the project as academic, private and non-commercial.
- [x] Only the latest `main` and corresponding private beta are supported.
- [x] Old commits, branches, forks and modified copies have no promised support.
- [x] No e-mail, form, user, service channel or deadline is invented.
- [x] Vulnerabilities are prohibited in Issues, Pull Requests, Discussions and
  comments.
- [x] Sensitive, personal, real residential and licensed data are prohibited.
- [x] Testing is limited to an owned local copy or expressly authorized
  temporary laboratory with fictitious data.
- [x] Remote beta testing, DoS, load testing, scanning, social engineering,
  credential attempts, third-party access and destructive actions are forbidden.
- [x] Internal receipt, triage, reproduction, classification, containment,
  correction, testing, human review, validation and disclosure are documented.
- [x] No SLA, guaranteed deadline, bounty, payment, 24-hour monitoring or legal
  safe harbor is promised.
- [x] The policy does not claim security, absence of vulnerabilities or complete
  NBR 5410 compliance.
- [x] Policy review triggers are documented.
- [x] `OPS-GH-001` is documented-addressed, with integration into `main` kept as
  the policy officialization gate.
- [x] Existing technical security documentation remains unchanged.
- [x] Human review approved the documentation before commit or integration.

## States

- Policy absent.
- Policy implemented in the phase branch.
- Documentation validated.
- Human review approved.
- Policy official after integration into `main`.

## Errors

Stop if a concrete contact channel or response deadline would need to be
invented.

Stop if implementation requires product, test, dependency, CI, GitHub setting
or deployment changes.

Stop if documentation could authorize remote testing or collection of real or
sensitive data.

## Compatibility

This is a documentation-only change. It must preserve all product behavior,
tests, dependencies, configuration and deployment state.

## Non-Functional Requirements

- Clear academic language without commercial claims.
- No confidential or licensed content.
- Reviewable Markdown and strict MkDocs compatibility.
- No Git write action or deploy.
