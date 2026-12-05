"""Fetch NYC weather and write time-series points to InfluxDB 3 Cloud Serverless."""
import os
from datetime import datetime, timezone

import requests
from influxdb_client_3 import InfluxDBClient3, Point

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
    required = ["INFLUX_URL", "INFLUX_TOKEN", "INFLUX_BUCKET"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError("Missing environment variables: " + ", ".join(missing))

    weather = fetch_weather()
    temperature = float(weather["temperature_2m"])
    apparent = float(weather["apparent_temperature"])
    precipitation = float(weather["precipitation"])
    humidity = float(weather["relative_humidity_2m"])
    wind = float(weather["wind_speed_10m"])

    timestamp = datetime.fromisoformat(weather["time"])
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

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
        .time(timestamp)
    )

    # InfluxDB 3 Cloud Serverless uses the bucket name as the database.
    with InfluxDBClient3(
        host=os.environ["INFLUX_URL"],
        token=os.environ["INFLUX_TOKEN"],
        database=os.environ["INFLUX_BUCKET"],
    ) as client:
        client.write(point)

    print("Successfully wrote enriched NYC weather point:", timestamp.isoformat())


if __name__ == "__main__":
    main()
