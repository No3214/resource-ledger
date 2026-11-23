# Changelog

All notable changes to this project are documented in this file.

## [0.1.1] - 2026-11-24

### Security & Hardening
- Reject non-regular input files (POSIX FIFOs, sockets, and devices, including symlinked FIFOs) via non-blocking descriptor opening and `stat.S_ISREG` verification so `validate_csv` never hangs on special files.
- Add `MANIFEST.in`, `twine check --strict` metadata verification in CI, and a commit-SHA-pinned OIDC Trusted Publishing `release.yml` workflow.

## [0.1.0] - 2026-11-20

### Added
- Initial offline electricity, water, and waste CSV validation and deterministic JSON/Markdown monthly reporting CLI (`resource-ledger`).
