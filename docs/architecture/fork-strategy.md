# Fork strategy

Learning Workbench keeps the upstream OpenWorker engine as a replaceable foundation and places educator behaviour in fork-owned domain modules, adapters, and UI surfaces. The first implementation uses a bounded fractions/number-sense workflow; later domains can register their own objective, probe, practice, and transfer strategies without adding education-specific conditionals to the general agent loop.

## Ownership

`FORK_TOUCHPOINTS.yml` is the machine-readable register of upstream-owned and shared-boundary files changed by the fork. New educator modules are fork-owned by default. Changes to `coworker/server/app.py`, `coworker/server/manager.py`, `coworker/config.py`, `coworker/cloud.py`, `coworker/secrets.py`, persistence initialization, central registries, Tauri configuration, and the application shell require an entry and focused tests.

## Synchronization

The weekly `sync-upstream.yml` workflow updates only `upstream-main`, verifies its SHA against the upstream default branch, and opens or updates one review PR into `main`. It never merges. `sync-main-to-develop.yml` opens the forward-sync PR needed to bring reviewed stable changes into active educator development. Feature work flows `edu/* -> develop -> main` through review.

## Product boundaries

The education layer owns learner workspaces, evidence, observations, interpretations, hypotheses, probes, practice plans, review schedules, transfer checks, reports, and approval state. It must preserve raw observations separately from model suggestions and must never store a clinical or high-stakes learner label as a confirmed fact.

## Data boundaries

The initial posture is adult-operated, local-first, pseudonymous, synthetic-demo-only during development, no required cloud account, no default telemetry, no managed connectors, explicit export/deletion, configurable retention, and approval before communication or other consequential actions. External model disclosure must be visible before sensitive content leaves the local device.
