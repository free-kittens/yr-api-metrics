# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Images are published to `ghcr.io/free-kittens/yr-api-metrics`, tagged with the
version and `latest`. From 1.1.0 they are for `linux/amd64` and `linux/arm64`;
earlier versions are `linux/arm64` only.

## [Unreleased]

### Added

- An example Grafana dashboard, `dashboards/yr-api-metrics.json`, with the
  weather for the current hour, a graph of each value, the exporter's health
  and credit to MET Norway.
- Prometheus alert rules, `alerts/yr-api-metrics-alerts.yml`, for when the
  exporter stops reporting, can't fetch the forecast, or stops polling. CI
  tests them with `promtool`.
- Each published image carries an SPDX SBOM listing what is inside it. See
  it with `docker buildx imagetools inspect ghcr.io/free-kittens/yr-api-metrics:<version> --format "{{ json .SBOM }}"`.
- An ANSI banner and badges at the top of the README.
- A daily osv-scanner scan of the repository and the published image. It
  fails only on vulnerabilities that have a fix.

### Changed

- The base image is pinned to a digest as well as `python:3.15-slim`.
- Pull request titles and commit messages follow Conventional Commits, checked
  in CI. Pull requests that add a dependency with a license outside the allow
  list fail.

## [1.1.0] - 2026-12-24

### Added

- Images for `linux/amd64` as well as `linux/arm64`. Pull requests build and
  test the image on both.
- Each published image has a signed build provenance attestation. Check it
  with `gh attestation verify`, as the README shows.

## [1.0.2] - 2026-12-23

### Changed

- The default `WEATHER_API_URL` is now Oslo (`lat=59.9139&lon=10.7522`), as an
  example. Set it to your own place. Coordinates should have at most four
  decimals, as MET Norway asks.
- The default `USER_AGENT` is now
  `yr-api-metrics/1.0 github.com/free-kittens/yr-api-metrics` instead of a
  placeholder address. MET Norway asks for a User-Agent that identifies you,
  so set your own contact details if you can.
- The README now covers the metrics, the settings, MET Norway's terms and the
  license of the data.

### Fixed

- `SECURITY.md` no longer claims that `/metrics` shows the coordinates. It
  doesn't, but the weather URL does, so keep that out of public files.

## [1.0.1] - 2026-12-23

No changes to the metrics.

### Changed

- Runs on Python 3.15 (`python:3.15-slim`), up from 3.12.
- `prometheus-client` 0.27.0 and `certifi` 2026.11.20.
- CI runs Ruff, installs the requirements and imports the app on every pull
  request, and builds the image. Actions are pinned to commit SHAs and
  Dependabot keeps pip packages, the base image and actions up to date.

### Added

- A security policy (`SECURITY.md`).

## [1.0.0] - 2026-12-23

The first published image. The exporter itself is the one written in July
2026: it reads the forecast from MET Norway's Locationforecast API and serves
it on `/metrics` (port 8000).

[Unreleased]: https://github.com/free-kittens/yr-api-metrics/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/free-kittens/yr-api-metrics/compare/v1.0.2...v1.1.0
[1.0.2]: https://github.com/free-kittens/yr-api-metrics/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/free-kittens/yr-api-metrics/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/free-kittens/yr-api-metrics/releases/tag/v1.0.0
