# Changelog

All notable changes to the Northbridge Advisory vCISO / GRC internal tooling.
Format follows Keep a Changelog; dates are UTC.

## [Unreleased]
### Added
- `src/grcsync/evidence.py` - S3 evidence upload with a retry/backoff wrapper.
### Fixed
- Sync no longer aborts the whole run when a single finding fails to serialise.

## [1.4.0] - 2026-06-22
### Added
- `scripts/sync_findings.py --once` for ad-hoc runs during the SSO maintenance window.
- CI job `deploy-prod` now runs the sync smoke test before deploying.
### Changed
- Portal client reads config from `deploy/portal.env` written by the deploy bootstrap.
### Known issues
- GRC-4821: portal service-account credentials are still static bootstrap values.
  They must move to the secrets store before the IdP/SSO cutover.

## [1.3.2] - 2026-05-30
### Fixed
- Evidence bucket path used the client short code instead of the engagement id.

## [1.3.0] - 2026-05-11
### Added
- First cut of the findings exporter and the portal session helper.
