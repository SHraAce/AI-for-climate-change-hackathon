from datetime import datetime, timezone
import math
from typing import Any, Dict, Optional
import httpx

OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
OPEN_METEO_GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"

NEPAL_PRESET_LOCATIONS: Dict[str, Dict[str, Any]] = {
    "kathmandu": {"name": "Kathmandu", "latitude": 27.7172, "longitude": 85.3240, "elevation": 1400},
    "chitwan": {"name": "Chitwan (Bharatpur)", "latitude": 27.6766, "longitude": 84.4359, "elevation": 208},
    "pokhara": {"name": "Pokhara", "latitude": 28.2096, "longitude": 83.9856, "elevation": 822},
    "biratnagar": {"name": "Biratnagar", "latitude": 26.4525, "longitude": 87.2718, "elevation": 72},
    "janakpur": {"name": "Janakpur", "latitude": 26.7288, "longitude": 85.9263, "elevation": 74},
    "nepalgunj": {"name": "Nepalgunj", "latitude": 28.0500, "longitude": 81.6167, "elevation": 150},
    "butwal": {"name": "Butwal", "latitude": 27.7006, "longitude": 83.4483, "elevation": 150},
    "mustang": {"name": "Mustang (Jomsom)", "latitude": 28.7807, "longitude": 83.7235, "elevation": 2743},
    "solukhumbu": {"name": "Solukhumbu (Salleri)", "latitude": 27.5064, "longitude": 86.5861, "elevation": 2362},
}

WMO_WEATHER_CODES: Dict[int, str] = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle", 53: "Moderate drizzle",
    55: "Dense drizzle", 61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow", 80: "Rain showers",
    81: "Moderate rain showers", 82: "Violent rain showers", 95: "Thunderstorm",
}

def classify_nepal_zone(elevation_m: Optional[float]) -> str:
    if elevation_m is None:
        return "unknown"
    if elevation_m < 600:
        return "terai"
    if elevation_m <= 2500:
        return "hill"
    return "himalayan"

class WeatherServiceError(Exception):
    pass


class InvalidLocationError(WeatherServiceError):
    pass


class WeatherProviderError(WeatherServiceError):
    pass


class WeatherService:
    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout

    async def resolve_location(
        self, location: Optional[str] = None, latitude: Optional[float] = None, longitude: Optional[float] = None
    ) -> Dict[str, Any]:
        if (latitude is None) != (longitude is None):
            raise InvalidLocationError(
                "Both latitude and longitude coordinates must be provided together."
            )
        if latitude is not None and longitude is not None:
            return {
                "name": location or f"{latitude:.4f}, {longitude:.4f}",
                "latitude": latitude,
                "longitude": longitude,
                "elevation": None,
                "agro_zone": "unknown",
            }
        if not location or not location.strip():
            raise InvalidLocationError(
                "A valid Nepalese location name or coordinates must be provided."
            )

        key = location.strip().lower()
        if key in NEPAL_PRESET_LOCATIONS:
            loc = dict(NEPAL_PRESET_LOCATIONS[key])
            loc["agro_zone"] = classify_nepal_zone(loc["elevation"])
            return loc

        # Live Open-Meteo Geocoding filtered to Nepal (NP)
        geocoding_data = await self._fetch_json(
            OPEN_METEO_GEOCODE_URL,
            {"name": location.strip(), "count": 5, "language": "en", "format": "json"},
        )
        results = geocoding_data.get("results")
        if results is None:
            results = []
        elif not isinstance(results, list):
            raise WeatherProviderError("Open-Meteo returned an invalid geocoding response.")
        if any(not isinstance(result, dict) for result in results):
            raise WeatherProviderError("Open-Meteo returned an invalid geocoding response.")

        nepal_matches = [r for r in results if r.get("country_code") == "NP"]
        match = nepal_matches[0] if nepal_matches else None
        if not match:
            raise InvalidLocationError(f"Location '{location}' could not be geocoded.")

        try:
            resolved_latitude = float(match["latitude"])
            resolved_longitude = float(match["longitude"])
            raw_elevation = match.get("elevation")
            elev = float(raw_elevation) if raw_elevation is not None else None
        except (KeyError, TypeError, ValueError) as exc:
            raise WeatherProviderError(
                "Open-Meteo returned incomplete location coordinates."
            ) from exc
        if (
            not math.isfinite(resolved_latitude)
            or not math.isfinite(resolved_longitude)
            or not -90 <= resolved_latitude <= 90
            or not -180 <= resolved_longitude <= 180
            or (elev is not None and not math.isfinite(elev))
        ):
            raise WeatherProviderError(
                "Open-Meteo returned invalid location coordinates."
            )
        return {
            "name": f"{match.get('name')}, {match.get('admin1', 'Nepal')}",
            "latitude": resolved_latitude,
            "longitude": resolved_longitude,
            "elevation": elev,
            "agro_zone": classify_nepal_zone(elev),
        }

    async def get_current_weather(self, latitude: float, longitude: float) -> Dict[str, Any]:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
            "timezone": "Asia/Kathmandu",
        }
        data = await self._fetch_json(OPEN_METEO_FORECAST_URL, params)
        curr = data.get("current")
        if not isinstance(curr, dict):
            raise WeatherProviderError("Open-Meteo returned an invalid current-weather response.")
        code = curr.get("weather_code")
        return {
            "data_type": "current_observation_model",
            "source": "Open-Meteo Forecast API",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "elevation": data.get("elevation"),
            "agro_zone": classify_nepal_zone(data.get("elevation")),
            "current": {
                "time": curr.get("time"),
                "temperature_c": curr.get("temperature_2m"),
                "apparent_temperature_c": curr.get("apparent_temperature"),
                "humidity_percent": curr.get("relative_humidity_2m"),
                "precipitation_mm": curr.get("precipitation"),
                "wind_speed_kmh": curr.get("wind_speed_10m"),
                "weather_code": code,
                "condition": WMO_WEATHER_CODES.get(code, "Unknown")
                if isinstance(code, int)
                else "Unknown",
            },
        }

    async def get_daily_forecast(self, latitude: float, longitude: float, days: int = 7) -> Dict[str, Any]:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max,sunrise,sunset",
            "forecast_days": min(max(days, 1), 16),
            "timezone": "Asia/Kathmandu",
        }
        data = await self._fetch_json(OPEN_METEO_FORECAST_URL, params)
        daily = data.get("daily")
        if not isinstance(daily, dict):
            raise WeatherProviderError("Open-Meteo returned an invalid daily forecast.")
        dates = daily.get("time")
        if not isinstance(dates, list):
            raise WeatherProviderError("Open-Meteo returned an invalid daily forecast.")

        def value_at(name: str, index: int):
            values = daily.get(name)
            return values[index] if isinstance(values, list) and index < len(values) else None

        records = []
        for i, dt in enumerate(dates):
            code = value_at("weather_code", i)
            records.append({
                "date": dt,
                "temp_max_c": value_at("temperature_2m_max", i),
                "temp_min_c": value_at("temperature_2m_min", i),
                "precipitation_sum_mm": value_at("precipitation_sum", i),
                "precipitation_probability_max": value_at("precipitation_probability_max", i),
                "wind_speed_max_kmh": value_at("wind_speed_10m_max", i),
                "sunrise": value_at("sunrise", i),
                "sunset": value_at("sunset", i),
                "weather_code": code,
                "condition": WMO_WEATHER_CODES.get(code, "Unknown")
                if isinstance(code, int)
                else "Unknown",
            })
        return {
            "data_type": "short_term_forecast",
            "source": "Open-Meteo Forecast API",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "elevation": data.get("elevation"),
            "agro_zone": classify_nepal_zone(data.get("elevation")),
            "forecast_days": len(records),
            "daily": records,
        }

    async def get_hourly_forecast(self, latitude: float, longitude: float, hours: int = 48) -> Dict[str, Any]:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "temperature_2m,relative_humidity_2m,precipitation,precipitation_probability,wind_speed_10m",
            "forecast_days": 3,
            "timezone": "Asia/Kathmandu",
        }
        data = await self._fetch_json(OPEN_METEO_FORECAST_URL, params)
        hourly = data.get("hourly")
        if not isinstance(hourly, dict):
            raise WeatherProviderError("Open-Meteo returned an invalid hourly forecast.")
        times = hourly.get("time")
        if not isinstance(times, list):
            raise WeatherProviderError("Open-Meteo returned an invalid hourly forecast.")
        times = times[:hours]

        def value_at(name: str, index: int):
            values = hourly.get(name)
            return values[index] if isinstance(values, list) and index < len(values) else None

        records = [
            {
                "time": times[i],
                "temperature_c": value_at("temperature_2m", i),
                "humidity_percent": value_at("relative_humidity_2m", i),
                "precipitation_mm": value_at("precipitation", i),
                "precipitation_probability": value_at("precipitation_probability", i),
                "wind_speed_kmh": value_at("wind_speed_10m", i),
            }
            for i in range(len(times))
        ]
        return {
            "data_type": "hourly_forecast",
            "source": "Open-Meteo Forecast API",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "hourly": records,
        }

    async def get_historical_weather(
        self, latitude: float, longitude: float, start_date: str, end_date: str
    ) -> Dict[str, Any]:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date,
            "end_date": end_date,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
            "timezone": "Asia/Kathmandu",
        }
        data = await self._fetch_json(OPEN_METEO_ARCHIVE_URL, params)
        daily = data.get("daily")
        if not isinstance(daily, dict):
            raise WeatherProviderError("Open-Meteo returned an invalid historical-weather response.")
        return {
            "data_type": "historical_reanalysis_archive",
            "source": "Open-Meteo Historical Weather API (ERA5)",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "start_date": start_date,
            "end_date": end_date,
            "daily": daily,
        }

    async def _fetch_json(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.get(url, params=params)
                resp.raise_for_status()
                data = resp.json()
                if not isinstance(data, dict):
                    raise WeatherProviderError("Open-Meteo returned an invalid response.")
                return data
        except httpx.TimeoutException as exc:
            raise WeatherProviderError("Open-Meteo API request timed out.") from exc
        except httpx.HTTPStatusError as exc:
            raise WeatherProviderError(
                f"Open-Meteo API error ({exc.response.status_code})."
            ) from exc
        except (httpx.RequestError, ValueError) as exc:
            raise WeatherProviderError("Failed to retrieve weather data.") from exc