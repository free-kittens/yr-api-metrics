# yr-api-metrics

A Prometheus exporter for the MET Norway (Yr) weather forecast for one place.
It runs as a container in people's homes, next to their own Prometheus and
Grafana, and is published to `ghcr.io/free-kittens/yr-api-metrics`.

This project follows the engineering baseline (BL-01 to BL-12). The person who
owns it is accountable for it; the AI helps.

This file is for every AI assistant used here. Tool-specific files
(`CLAUDE.md`) only point to it.

## Commands

- Lint: `ruff check .`
- Test: `python -m compileall -q . && python -c "import app"`
- Alert rules: `docker run --rm -v "$PWD/alerts:/src:ro" --entrypoint promtool prom/prometheus:v3.17.0 test rules /src/yr-api-metrics-alerts.test.yml`
- README banner: `python3 scripts/banner.py` (CI runs it with `--check`)
- Run locally: see the README's Development section. Use the Oslo URL, never a real home.
- Build the image: `docker build -t yr-api-metrics .`
- Release: a `chore: release vX.Y.Z` pull request that only updates
  `CHANGELOG.md`, then the person pushes a signed `vX.Y.Z` tag on `main`.
  `image.yml` publishes the image. Never tag or publish by hand.

## Conventions

- Every change is a pull request. Never merge, never push to `main`.
- Pull request titles and commits follow Conventional Commits:
  `<type>(<scope>): <summary>`. `commits.yml` checks them.
- Renaming or removing a metric or setting breaks people's dashboards and
  alerts: it's a breaking change (`feat!:`) and needs a changelog entry.
- New metrics go in the README's table, the dashboard where useful, and the
  banner's list in `scripts/banner.py` if they're important.
- Actions are pinned to a commit SHA with the version as a comment; images to
  `name:version@sha256:<index digest>`.
- Add a line to `CHANGELOG.md` under `## [Unreleased]` for anything a user
  would notice.

## Never

- Use a real home location in code, tests, examples or issues. Use Oslo.
- Make the exporter talk to anything but MET Norway (no telemetry, analytics or
  update checks).
- Break MET Norway's terms: send an identifying User-Agent, at most four
  decimals in coordinates.
- Skip, weaken or delete a failing check to make it pass.

## Decisions

- 2026-12-29: dependency licenses are checked against a permissive allow list
  in `test.yml` (MIT, Apache, BSD, ISC, MPL-2.0 and similar), because the image
  is published for anyone to run. `certifi` is MPL-2.0.
- 2026-12-29: `osv-scan.yml` scans the repo and the latest published image
  every morning. Its `IMAGES` pin is updated by hand at each release, because
  Dependabot doesn't update workflow `env`.

## Lessons

- None yet.
