# Phase 0 preflight — 2026-07-27

This audit records the pristine upstream checkout used to establish the fork. No real learner, school, disability, medical, behavioural, family, or individualized-education-plan data was used.

## Repository and provenance

- Upstream repository: `https://github.com/andrewyng/openworker.git`
- Upstream default branch at audit time: `main`
- Foundation commit: `db93d75bf634e3a855b29e00d8f5d677438cac1f`
- Root license: MIT, copyright `(c) 2024 Andrew Ng`
- Fork: `https://github.com/H-H-E/openworker-edu`
- Fork relationship: verified as a GitHub fork whose parent is `andrewyng/openworker`
- Product name: provisional `Learning Workbench`

The parent workspace was a dirty multi-project repository, so the upstream project was cloned into a separate nested checkout at `openworker-edu`. The parent repository was not modified.

## Branch and remote state

- `upstream-main`, `main`, and `develop` were created at the foundation SHA.
- `origin`: `git@github.com:H-H-E/openworker-edu.git`
- `upstream` fetch: `https://github.com/andrewyng/openworker.git`
- `upstream` push: `DISABLED`
- This host had no usable SSH key; authenticated explicit HTTPS publication was used while retaining the required SSH-form origin.

## Baseline tests

| Command | Result |
|---|---|
| `.venv/bin/pytest tests -q` | 889 passed, 1 skipped, 1 deprecation warning |
| `npm test` in `surfaces/gui` | 12 files passed, 68 tests passed |
| `npm run build` in `surfaces/gui` | Passed; dynamic-import and large-chunk warnings |
| `npm run e2e` | Initial run blocked by `ENOSPC` file-watcher limit; polling retry was in progress during the audit and is not treated as a pass here |
| `cargo fetch/test/check` | Blocked: `cargo` is not installed on the audit host |
| `npm ci` | Completed; npm reported 7 vulnerabilities: 3 moderate, 3 high, 1 critical |

## Couplings found

- Cloud API default: `https://api.openworker.com`
- Auth0 domain: `opencoworker.us.auth0.com`
- Auth0 client ID and audience are embedded in `coworker/config.py`
- Managed relay default: `wss://l4z1paxb83.execute-api.us-east-1.amazonaws.com/ocw-connect`
- Telemetry is default-on for signed-in users in `coworker/cloud.py`
- Tauri updater trusts `download.openworker.com/latest.json`, the upstream GitHub release manifest, and an upstream public key in `surfaces/gui/src-tauri/tauri.conf.json`
- Desktop state and logs default to the `coworker` state directory in Python and Rust
- Package scripts, executable names, publisher, product name, application identifier, updater artifact names, UI copy, and icons are upstream-branded

## High-risk touchpoints

`coworker/config.py`, `coworker/cloud.py`, `coworker/secrets.py`, `coworker/server/app.py`, `coworker/server/manager.py`, `surfaces/gui/src-tauri/tauri.conf.json`, `surfaces/gui/src-tauri/src/lib.rs`, release workflows, packaging scripts, central frontend navigation, and dependency manifests require shared-boundary review. They are not educator-owned merely because the fork needs to change them.

## Proposed phases

1. Establish branch, synchronization, ownership, and CI policy.
2. Separate product identity/state and disable upstream updater/cloud/telemetry defaults.
3. Add fork-owned education domain and persistence boundary.
4. Implement the fractions/number-sense Evidence → Probe → Practice → Review → Summary vertical slice.
5. Add adult-reviewed exports, session/report drafts, and privacy/retention controls.
6. Run full regression, security, licensing, threat-model, and synthetic end-to-end validation.
