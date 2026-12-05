"""Fetch NYC weather, enrich it, and write time-series points to InfluxDB v2."""
import os
from datetime import datetime, timezone

import requests
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
NYC = {"latitude": 40.7128, "longitude": -74.0060}


def fetch_weather():
    params = {
        **NYC,
        "timezone": "UTC",
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
    }
    response = requests.get(WEATHER_URL, params=params, timeout=30)
    response.raise_for_status()
    current = response.json()["current"]
    current["time"] = current.get("time") or datetime.now(timezone.utc).isoformat()
    return current


def main():
    required = ["INFLUX_URL", "INFLUX_TOKEN", "INFLUX_ORG", "INFLUX_BUCKET"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError("Missing environment variables: " + ", ".join(missing))

    weather = fetch_weather()
    temperature = float(weather["temperature_2m"])
    apparent = float(weather["apparent_temperature"])
    precipitation = float(weather["precipitation"])
    humidity = float(weather["relative_humidity_2m"])
    wind = float(weather["wind_speed_10m"])

    point = (
        Point("nyc_weather")
        .tag("city", "New York")
        .tag("precipitation_state", "wet" if precipitation > 0 else "dry")
        .field("temperature_c", temperature)
        .field("apparent_temperature_c", apparent)
        .field("humidity_pct", humidity)
        .field("precipitation_mm", precipitation)
        .field("wind_speed_kmh", wind)
        .field("weather_code", int(weather["weather_code"]))
        .field("apparent_temperature_delta_c", apparent - temperature)
        .time(datetime.fromisoformat(weather["time"]).replace(tzinfo=timezone.utc))
    )

    with InfluxDBClient(
        url=os.environ["INFLUX_URL"],
        token=os.environ["INFLUX_TOKEN"],
        org=os.environ["INFLUX_ORG"],
    ) as client:
        writer = client.write_api(write_options=SYNCHRONOUS)
        writer.write(
            bucket=os.environ["INFLUX_BUCKET"],
            org=os.environ["INFLUX_ORG"],
            record=point,
        )
    print("Successfully wrote enriched NYC weather point:", weather["time"])


if __name__ == "__main__":
    main()
