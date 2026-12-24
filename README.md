# yr-api-metrics

Fetches the weather forecast for one place from
[MET Norway's Locationforecast API](https://api.met.no/weatherapi/locationforecast/2.0/documentation),
the same data [Yr](https://www.yr.no/) shows, and exposes the values for the
current hour as Prometheus metrics. It's handy next to indoor sensors, so a
graph of the humidity inside can be read against the weather outside.

## Metrics

| Metric | What it is |
| --- | --- |
| `weather_air_temperature_celsius` | air temperature |
| `weather_relative_humidity_percent` | relative humidity |
| `weather_air_pressure_at_sea_level_hpa` | air pressure at sea level |
| `weather_cloud_area_fraction_percent` | cloud cover |
| `weather_wind_speed_meters_per_second` | wind speed |
| `weather_wind_from_direction_degrees` | where the wind comes from, 0 is north |
| `weather_next_1_hours_precipitation_amount_mm` | expected rain or snow in the next hour |
| `weather_next_6_hours_precipitation_amount_mm` | the same for the next 6 hours |
| `weather_next_12_hours_precipitation_amount_mm` | the same for the next 12 hours, when the API has it |
| `weather_forecast_timestamp_seconds` | the hour these values are for, as a Unix timestamp |
| `weather_exporter_up` | 1 when the last fetch worked, otherwise 0 |
| `weather_exporter_last_success_timestamp_seconds` | when a fetch last worked |
| `weather_exporter_scrape_duration_seconds` | how long the last fetch took |

The usual `python_*` and `process_*` metrics from the Prometheus client are
there too.

These are forecast values, not measurements. MET Norway updates the forecast
often and the first hour is usually close, but it can't see the shower over
your house.

## Settings

| Variable | Default | What it is |
| --- | --- | --- |
| `WEATHER_API_URL` | see `app.py` | the forecast URL, with your coordinates |
| `USER_AGENT` | see `app.py` | how the exporter identifies itself to MET Norway |
| `POLL_INTERVAL_SECONDS` | `900` | seconds between fetches |
| `REQUEST_TIMEOUT_SECONDS` | `15` | how long to wait for the API |
| `PORT` | `8000` | port for `/metrics` |
| `LISTEN_HOST` | `0.0.0.0` | address to listen on |
| `LOG_LEVEL` | `INFO` | Python log level |

Set `WEATHER_API_URL` to your own place. The `compact` forecast is enough, and
MET Norway asks for no more than four decimals in the coordinates. For Oslo:

```text
https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=59.9139&lon=10.7522&altitude=10
```

`altitude` is in meters and optional, but it makes the temperature more
accurate.

Also set `USER_AGENT` to something that says who you are, such as
`yr-api-metrics/1.0 you@example.com`. MET Norway's
[terms of service](https://api.met.no/doc/TermsOfService) ask for a
`User-Agent` that names the application and gives an email address or website
for its owner, and say that clients they can't contact risk being blocked
without warning.

## Running it

Images are published to `ghcr.io/free-kittens/yr-api-metrics`. Each release
has its own tag, such as `1.0.1`, and `latest` follows the newest. From
version 1.1.0 they run on `linux/amd64` (regular PCs and servers) and
`linux/arm64`, such as a Raspberry Pi with a 64-bit OS. Older versions are
`linux/arm64` only.

With Docker Compose:

```yaml
services:
  yr-api-metrics:
    image: ghcr.io/free-kittens/yr-api-metrics:1.0.1
    container_name: yr-api-metrics
    ports:
      - "8000:8000"
    environment:
      WEATHER_API_URL: "https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=59.9139&lon=10.7522&altitude=10"
      USER_AGENT: "yr-api-metrics/1.0 you@example.com"
    restart: unless-stopped
```

Or with plain Docker:

```bash
docker run -d --name yr-api-metrics -p 8000:8000 \
  -e WEATHER_API_URL='https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=59.9139&lon=10.7522&altitude=10' \
  -e USER_AGENT='yr-api-metrics/1.0 you@example.com' \
  ghcr.io/free-kittens/yr-api-metrics:1.0.1
```

Then check `http://<host>:8000/metrics`. The exporter fetches the forecast as it
starts, so the values are there within a few seconds. `/healthz` answers `ok` as
long as the exporter runs, whether or not the last fetch worked.

### Prometheus

```yaml
scrape_configs:
  - job_name: weather
    static_configs:
      - targets: ["<exporter-host>:8000"]
```

The values only change every `POLL_INTERVAL_SECONDS`, so a scrape interval of a
minute or more is plenty.

### Checking an image

From version 1.1.0 each image has a signed build provenance attestation, which
shows that it was built by this repository's workflow from a tagged commit.
With the [GitHub CLI](https://cli.github.com):

```bash
gh attestation verify oci://ghcr.io/free-kittens/yr-api-metrics:1.1.0 \
  --repo free-kittens/yr-api-metrics
```

## Known limits

- **Old values stay when a fetch fails.** `weather_exporter_up` drops to 0, but
  the weather metrics keep the last values they had. Use `weather_exporter_up`
  or `weather_forecast_timestamp_seconds` in alerts to catch that.
- **It doesn't follow MET Norway's caching headers.** The terms say not to
  fetch again before the time in the `Expires` header, and to use
  `If-Modified-Since`. The exporter does neither and fetches on its own
  interval, so keep `POLL_INTERVAL_SECONDS` at the default 15 minutes or
  longer.

## Development

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
WEATHER_API_URL='https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=59.9139&lon=10.7522' \
  USER_AGENT='yr-api-metrics-dev you@example.com' python app.py
```

Pull requests run [Ruff](https://docs.astral.sh/ruff/), check that the app
imports, and build and start the image. To check locally:

```bash
ruff check .
docker build -t yr-api-metrics .
```

A release is a tag such as `v1.0.2` on `main`. Its workflow publishes the image.

## License and data

The code is under the [BSD 2-Clause License](LICENSE). The weather data comes
from MET Norway under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
and [NLOD 2.0](https://data.norge.no/nlod/en/2.0), so a dashboard that shows it
should credit them.
