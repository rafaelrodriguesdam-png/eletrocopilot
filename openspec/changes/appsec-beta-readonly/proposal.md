# Proposal - appsec-beta-readonly

## Problem

The private beta is available to selected testers, so the project needs a
read-only AppSec review plan before deeper remote testing.

## Motivation

Security findings should be reproducible, scoped and reviewed before any
correction. The audit must not attack the remote app.

## Expected Result

A future phase will produce a read-only AppSec audit report for the beta.

## Scope

- Review JSON size limits.
- Review environment and load count limits.
- Review text length limits.
- Review CSV Formula Injection.
- Review Markdown injection.
- Review `unsafe_allow_html`.
- Review secret files.
- Review dependencies.
- Review tracebacks.
- Review personal data risks.
- Review session isolation.
- Review Streamlit Community Cloud configuration.

## Out of Scope

- No remote attack.
- No network scanning.
- No automatic correction.
- No product behavior change in this pilot.

## Risks

- False positives if a vector is not applicable to Streamlit.
- Confusing a recommendation with a confirmed vulnerability.

## Required Approval

Human approval is required before running the future audit.
