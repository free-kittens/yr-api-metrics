# yr-api-metrics

Small Python exporter that polls MET Norway's location forecast API and exposes the latest weather values as Prometheus metrics.

## Exposed metrics

- `weather_air_pressure_at_sea_level_hpa`
- `weather_air_temperature_celsius`
- `weather_cloud_area_fraction_percent`
- `weather_relative_humidity_percent`
- `weather_wind_from_direction_degrees`
- `weather_wind_speed_meters_per_second`
- `weather_next_1_hours_precipitation_amount_mm`
- `weather_next_6_hours_precipitation_amount_mm`
- `weather_next_12_hours_precipitation_amount_mm`
- `weather_forecast_timestamp_seconds`
- `weather_exporter_last_success_timestamp_seconds`
- `weather_exporter_up`
- `weather_exporter_scrape_duration_seconds`

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then scrape `http://localhost:8000/metrics`.

## Run with Docker

```bash
docker build -t yr-api-metrics .
docker run --rm -p 8000:8000 yr-api-metrics
```

## Run with Docker Compose

```bash
docker compose up --build
```

The exporter is available at `http://localhost:8000/metrics`.

## Prometheus scrape config example

Use this in your Prometheus `prometheus.yml`:

```yaml
global:
	scrape_interval: 30s

scrape_configs:
	- job_name: "yr_api_metrics"
		metrics_path: /metrics
		static_configs:
			- targets: ["host.docker.internal:8000"]
```

If Prometheus runs on the same host outside Docker, `localhost:8000` also works.

## Configuration

Environment variables:

- `WEATHER_API_URL`: override the MET Norway endpoint.
- `POLL_INTERVAL_SECONDS`: refresh interval, default `900`.
- `REQUEST_TIMEOUT_SECONDS`: request timeout, default `15`.
- `PORT`: HTTP port, default `8000`.
- `USER_AGENT`: HTTP user agent sent to the weather API.