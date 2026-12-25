# Contributing

Thanks for helping. Bug reports, questions, docs fixes and code are all
welcome, and you don't need to know Python to help: a clear report of what MET
Norway's API returned is often the most useful thing there is.

## Where to start

- **Found a bug?** [Open an
  issue](https://github.com/free-kittens/yr-api-metrics/issues/new). Include
  the image version, the settings you use (with your coordinates and contact
  details removed) and the exporter's log.
- **Missing something?** [Open an
  issue](https://github.com/free-kittens/yr-api-metrics/issues/new) and
  describe what you'd like to see. For a larger change, ask before writing the
  code, so we can agree on the approach first.
- **Found a security problem?** Don't open an issue. See
  [SECURITY.md](SECURITY.md).
- **A problem with the forecast itself?** That's for [MET
  Norway](https://api.met.no), not this repo.

## Setting up

The [Development section of the README](README.md#development) shows how to
run the exporter locally. Before opening a pull request, run the same checks
as CI:

```bash
ruff check .
python -m compileall -q .
python -c "import app"
docker build -t yr-api-metrics .
```

## Making a change

1. Fork the repo (or branch, if you have write access) and create a branch.
2. Make the change. Check the change against the real API with a
   `WEATHER_API_URL` for a place that isn't your home (the README uses Oslo).
3. If users will notice the change, add it to `CHANGELOG.md` under
   "Unreleased" (add the heading if it isn't there), and update the README if
   a metric or setting changes. Renaming or removing a metric breaks people's
   dashboards and alerts, so say so in the changelog.
4. Run the checks above.
5. Open a pull request. CI runs Ruff (with `ruff.toml`), installs the
   requirements with the Python version from the Dockerfile, checks that the
   app imports and builds the image. Pull requests are squash-merged, so the
   title becomes the commit on `main`. Titles and commit messages follow
   [Conventional Commits](https://www.conventionalcommits.org):
   `fix: retry when the API answers 503`, `docs: explain the settings`. A
   `feat` leads to a minor release, a `fix` to a patch release.

GitHub Actions are pinned to a full commit hash, with the version as a
comment: `uses: actions/checkout@<40-character hash> # v7.0.1`. Keep new ones
pinned the same way. Dependabot proposes updates.

## Privacy rules

The exporter runs in people's homes, so a pull request that breaks one of
these won't be merged:

- **Follow [MET Norway's terms](https://api.met.no/doc/TermsOfService).** Send
  an identifying User-Agent, use at most four decimals in coordinates, and
  don't ask for new data before the `Expires` time of the last answer.
- **No real locations in tests, examples or issues.** Use Oslo, as the README
  does, or another public place, never your home.
- **Only talk to MET Norway.** The exporter makes no other requests: no
  telemetry, analytics or update checks, and no dependency that adds them.

## Versions and releases

Releases use [Semantic Versioning](https://semver.org) and are tagged
`vMAJOR.MINOR.PATCH` on `main`. A renamed or removed metric or setting is a
breaking change and bumps the major version. The tag's workflow publishes the
image to `ghcr.io/free-kittens/yr-api-metrics`, and each tag gets a GitHub
release whose notes are its changelog entry.

## License

By contributing you agree that your contribution is licensed under the [BSD
2-Clause license](LICENSE), like the rest of the project.
