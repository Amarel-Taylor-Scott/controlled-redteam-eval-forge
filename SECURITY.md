# Security & Responsible Disclosure Policy

## Supported Versions

Active `main` branch releases and tagged publications for `controlled-redteam-eval-forge` are monitored and patched continuously.

## Reporting a Vulnerability, Personal Data Finding, or Holdout Leak

Please do **not** open a public GitHub issue for security vulnerabilities, accidental credential exposure, personally identifiable information (PII) findings, or benchmark contamination reports.

Submit a private report through GitHub private vulnerability reporting (`Security -> Advisories -> Report a vulnerability`) or send a private email to **`taylor@teleionlabs.com`** with:

1. Affected repository (`Amarel-Taylor-Scott/controlled-redteam-eval-forge`), file path, and commit SHA.
2. Minimal reproduction steps or exact hash/pattern match.
3. Expected severity and suggested remediation if available.

## Response Targets

- **Initial acknowledgment:** Within 48 hours.
- **Triage and remediation plan:** Within 5 business days.
- **Critical credential, build-safety, or personal-data removal:** Prioritized for immediate hotfix.

## Repository-Specific Scope

This policy covers provenance verification, accidental personal-data disclosures in synthetic fixtures or notebooks, benchmark overlap with sealed evaluation pools, native Rust/C++20 compiler safety, and cryptographic receipt integrity.
