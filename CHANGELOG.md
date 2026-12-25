# Changelog

Images are published to `ghcr.io/free-kittens/yr-api-metrics`, tagged with the
version and `latest`. From 1.1.0 they are for `linux/amd64` and `linux/arm64`;
earlier versions are `linux/arm64` only.

## Unreleased

- Added: each published image carries an SPDX SBOM listing what is inside it.
  See it with `docker buildx imagetools inspect ghcr.io/free-kittens/yr-api-metrics:<version> --format "{{ json .SBOM }}"`.

## 1.1.0 (2026-12-24)

- Added: images for `linux/amd64` as well as `linux/arm64`. Pull requests
  build and test the image on both.
- Added: each published image has a signed build provenance attestation.
  Check it with `gh attestation verify`, as the README shows.

## 1.0.2 (2026-12-23)

- Changed: the default `WEATHER_API_URL` is now Oslo
  (`lat=59.9139&lon=10.7522`), as an example. Set it to your own place.
  Coordinates should have at most four decimals, as MET Norway asks.
- Changed: the default `USER_AGENT` is now
  `yr-api-metrics/1.0 github.com/free-kittens/yr-api-metrics` instead of a
  placeholder address. MET Norway asks for a User-Agent that identifies
  you, so set your own contact details if you can.
- The README now covers the metrics, the settings, MET Norway's terms and
  the license of the data.
- `SECURITY.md` no longer claims that `/metrics` shows the coordinates. It
  doesn't, but the weather URL does, so keep that out of public files.

## 1.0.1 (2026-12-23)

No changes to the metrics.

- Runs on Python 3.15 (`python:3.15-slim`), up from 3.12.
- `prometheus-client` 0.27.0 and `certifi` 2026.11.20.
- CI runs Ruff, installs the requirements and imports the app on every pull
  request, and builds the image. Actions are pinned to commit SHAs and
  Dependabot keeps pip packages, the base image and actions up to date.
- Added a security policy (`SECURITY.md`).

## 1.0.0 (2026-12-23)

The first published image. The exporter itself is the one written in July
2026: it reads the forecast from MET Norway's Locationforecast API and
serves it on `/metrics` (port 8000).
