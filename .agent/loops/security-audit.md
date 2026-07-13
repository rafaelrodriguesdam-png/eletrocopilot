# Security Audit Loop

## Trigger

Approved security audit specification.

## Objective

Perform a read-only security review and produce reproducible findings.

## Inputs

- Audit specification.
- Source code.
- Tests.
- Deployment documentation.
- Fictitious local data.

## Permissions

- Read files.
- Run local read-only checks.
- Use local or authorized temporary reproductions.
- Produce only the audit report defined by the approved specification.

Read-only means the loop may inspect and report, but may not change project
files, state, configuration or infrastructure.

## Prohibitions

- Do not change production code.
- Do not create or modify existing tests before human approval.
- Do not change configuration.
- Do not change dependencies.
- Do not change CI.
- Do not change infrastructure.
- Do not run Git write actions.
- Do not stage or run `git add`.
- Do not commit.
- Do not merge.
- Do not rebase.
- Do not checkout or switch.
- Do not restore.
- Do not reset.
- Do not clean.
- Do not stash.
- Do not push.
- Do not deploy.
- Do not attack the remote environment.
- Do not scan networks.
- Do not access tester data.
- Do not create destructive payloads.
- Do not exploit Streamlit infrastructure.
- Do not automatically correct findings.

## Cycle

1. Read `AGENTS.md`.
2. Read the audit specification.
3. Inventory surfaces.
4. Classify each vector as applicable or not applicable.
5. Reproduce applicable findings locally when safe.
6. Separate fact, hypothesis and recommendation.
7. Propose tests in the report when useful.
8. Do not create or modify tests before human approval.

## Checks

- No remote attack.
- No secret exposure.
- Every confirmed finding has evidence.
- Non-applicable vectors are marked explicitly.

## Stop Rule

Stop when credentials, remote probing, destructive input, tester data or unclear
scope would be required.

## Final States

- SEM ACHADOS CONFIRMADOS.
- ACHADOS PARA REVISAO.
- BLOQUEADO.
- ESCOPO INSUFICIENTE.

## Required Output

Audit report with evidence, severity, applicability and recommended next step.
