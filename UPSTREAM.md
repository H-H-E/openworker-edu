# Upstream and fork maintenance

Learning Workbench is an independent educator-focused fork derived from OpenWorker. It is not affiliated with or endorsed by the original authors. The source relationship is retained for provenance and maintenance.

## Repository and remotes

- Upstream: `https://github.com/andrewyng/openworker.git`
- Fork: `https://github.com/H-H-E/openworker-edu.git`
- Configured `origin`: `git@github.com:H-H-E/openworker-edu.git`
- Configured `upstream` fetch URL: `https://github.com/andrewyng/openworker.git`
- Configured `upstream` push URL: `DISABLED`

This checkout uses authenticated explicit HTTPS URLs for publication when an SSH key is unavailable. The configured origin remains the required SSH URL. Never add credentials to the upstream remote. For a deliberate, clean upstream contribution only, use an explicit one-shot push target, then restore the disabled push URL:

```sh
git push https://github.com/andrewyng/openworker.git upstream-fix/<description>:<branch>
git remote set-url --push upstream DISABLED
```

## Branch roles and invariants

- `upstream-main`: exact mirror of the upstream repository's current default branch. It contains no educator commits and is updated only by reviewed synchronization automation.
- `main`: stable fork release source. It receives upstream changes through reviewed PRs and educator releases from `develop`; it is never force-pushed.
- `develop`: educator integration branch. It receives reviewed forward-sync PRs from `main` and educator feature PRs; it is never force-pushed.
- `edu/<short-description>`: educator feature branches created from `develop`.
- `upstream-fix/<short-description>`: clean general fixes created directly from `upstream-main`; never include educator branding, education models, or fork infrastructure.

Allowed flow:

```text
andrewyng/openworker default branch -> upstream-main -> reviewed PR -> main -> reviewed PR -> develop -> edu/*
upstream-main -> upstream-fix/* -> deliberate upstream PR only
```

There is no two-way automatic synchronization. Fork changes never flow to `upstream-main`.

## Manual mirror sequence

The following is the recovery sequence when the upstream default branch is `main`:

```sh
git fetch upstream
git switch upstream-main
git reset --hard upstream/main
git push origin upstream-main --force-with-lease
```

Normal operation uses the synchronization workflow and a PR. Do not perform the local merge directly as a substitute for review. The reviewed integration shape is:

```sh
git switch main
git merge --no-ff upstream-main
```

On GitHub, accept the upstream PR with a merge commit so upstream commit sequence and authorship remain visible. Then run the main-to-develop workflow and review its forward-sync PR.

## Conflict resolution

Read `FORK_TOUCHPOINTS.yml` before resolving a conflict.

- Upstream-owned: prefer upstream behaviour and relocate educator logic to an adapter or extension point.
- Fork-owned: preserve Learning Workbench behaviour and reapply only the minimum shared boundary needed.
- Shared boundary: stop and require maintainer review; update the touchpoint register and add a regression test.

Never resolve a conflict by copying learner data, credentials, or real school records into fixtures.

## Contamination recovery

If `upstream-main` contains a commit not reachable from the fetched upstream default branch, synchronization must fail. Preserve the contaminated ref for investigation, identify the accidental commit, and repair only the mirror branch from the verified upstream SHA using the dedicated synchronization workflow or an explicitly reviewed maintainer action. Never merge `main`, `develop`, or an `edu/*` branch into `upstream-main`.

## Emergency security updates

1. Manually trigger upstream synchronization.
2. Classify the update and inspect security-sensitive files.
3. Run security-focused, backend, frontend, and fork-safety tests.
4. Review `FORK_TOUCHPOINTS.yml` and resolve conflicts explicitly.
5. Merge the upstream PR into `main` with a merge commit.
6. Immediately review the generated `main` to `develop` PR.
7. Create a fork release only after release safety checks pass.
8. Document any temporary feature disablement.

This path is fast but does not bypass review, tests, branch protection, or artifact-signing controls.
