import calendar
import json
import logging
import os
import ssl
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import certifi
from prometheus_client import CONTENT_TYPE_LATEST, Gauge, generate_latest


logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(message)s",
)

# The default is Oslo, as an example. Set WEATHER_API_URL to your own place.
API_URL = os.getenv(
    "WEATHER_API_URL",
    "https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=59.9139&lon=10.7522&altitude=10",
)
LISTEN_HOST = os.getenv("LISTEN_HOST", "0.0.0.0")
LISTEN_PORT = int(os.getenv("PORT", "8000"))
POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "900"))
REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "15"))
USER_AGENT = os.getenv(
    "USER_AGENT",
    "yr-api-metrics/1.0 github.com/free-kittens/yr-api-metrics",
)
SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())


FORECAST_TIME = Gauge(
    "weather_forecast_timestamp_seconds",
    "Unix timestamp for the forecast data currently exported.",
)
LAST_SUCCESS = Gauge(
    "weather_exporter_last_success_timestamp_seconds",
    "Unix timestamp of the last successful weather API refresh.",
)
UP = Gauge(
    "weather_exporter_up",
    "Whether the most recent weather API refresh succeeded.",
)
SCRAPE_DURATION = Gauge(
    "weather_exporter_scrape_duration_seconds",
    "Duration of the last weather API refresh in seconds.",
)

DETAIL_GAUGES = {
    "air_pressure_at_sea_level": Gauge(
        "weather_air_pressure_at_sea_level_hpa",
        "Air pressure at sea level in hectopascals.",
    ),
    "air_temperature": Gauge(
        "weather_air_temperature_celsius",
        "Air temperature in degrees Celsius.",
    ),
    "cloud_area_fraction": Gauge(
        "weather_cloud_area_fraction_percent",
        "Cloud area fraction in percent.",
    ),
    "relative_humidity": Gauge(
        "weather_relative_humidity_percent",
        "Relative humidity in percent.",
    ),
    "wind_from_direction": Gauge(
        "weather_wind_from_direction_degrees",
        "Wind direction in degrees.",
    ),
    "wind_speed": Gauge(
        "weather_wind_speed_meters_per_second",
        "Wind speed in meters per second.",
    ),
}

PRECIPITATION_GAUGES = {
    "next_1_hours": Gauge(
        "weather_next_1_hours_precipitation_amount_mm",
        "Forecast precipitation amount for the next 1 hour in millimeters.",
    ),
    "next_6_hours": Gauge(
        "weather_next_6_hours_precipitation_amount_mm",
        "Forecast precipitation amount for the next 6 hours in millimeters.",
    ),
    "next_12_hours": Gauge(
        "weather_next_12_hours_precipitation_amount_mm",
        "Forecast precipitation amount for the next 12 hours in millimeters.",
    ),
}


def iso_timestamp_to_epoch(timestamp: str) -> float:
    return calendar.timegm(time.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ"))


def fetch_payload() -> dict[str, Any]:
    request = Request(
        API_URL,
        headers={
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    with urlopen(
        request,
        timeout=REQUEST_TIMEOUT_SECONDS,
        context=SSL_CONTEXT,
    ) as response:
        return json.load(response)


def update_metrics(payload: dict[str, Any]) -> None:
    first_timeseries = payload["properties"]["timeseries"][0]
    details = first_timeseries["data"]["instant"]["details"]

    FORECAST_TIME.set(iso_timestamp_to_epoch(first_timeseries["time"]))

    for source_name, gauge in DETAIL_GAUGES.items():
        if source_name in details:
            gauge.set(details[source_name])

    for period_name, gauge in PRECIPITATION_GAUGES.items():
        period = first_timeseries["data"].get(period_name, {})
        amount = period.get("details", {}).get("precipitation_amount")
        if amount is not None:
            gauge.set(amount)


def refresh_metrics_forever() -> None:
    while True:
        started_at = time.time()
        try:
            payload = fetch_payload()
            update_metrics(payload)
            LAST_SUCCESS.set(time.time())
            UP.set(1)
            logging.info("Weather metrics updated successfully")
        except (HTTPError, URLError, KeyError, ValueError, OSError) as error:
            UP.set(0)
            logging.exception("Weather metrics refresh failed: %s", error)
        finally:
            SCRAPE_DURATION.set(time.time() - started_at)

        time.sleep(POLL_INTERVAL_SECONDS)


class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/healthz":
            body = b"ok\n"
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path != "/metrics":
            body = b"not found\n"
            self.send_response(HTTPStatus.NOT_FOUND)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        payload = generate_latest()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", CONTENT_TYPE_LATEST)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: Any) -> None:
        logging.debug("HTTP %s", format % args)


def main() -> None:
    polling_thread = threading.Thread(target=refresh_metrics_forever, daemon=True)
    polling_thread.start()

    server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), MetricsHandler)
    logging.info("Serving metrics on http://%s:%s/metrics", LISTEN_HOST, LISTEN_PORT)
    server.serve_forever()


if __name__ == "__main__":
    main()