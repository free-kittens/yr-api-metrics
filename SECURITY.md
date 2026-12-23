# Security

## Reporting a problem

Please don't report security problems in public issues.

Use GitHub's private reporting instead: go to the
[Security tab](https://github.com/free-kittens/yr-api-metrics/security)
and choose **Report a vulnerability**. Only the maintainer sees the report.

Say what the problem is, how to reproduce it and which versions are affected.
You'll get an answer within a week. Once a fix is released, the advisory is
published and you're credited unless you'd rather not be.

## Supported versions

Only the latest release gets security fixes.

## Running the exporter

The exporter needs no secrets. Its weather URL contains the coordinates you ask
about, so if they are your home, keep that URL out of public repositories and
shared compose files. `/metrics` doesn't show the coordinates.
