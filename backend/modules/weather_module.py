import logging

import httpx

from backend.schemas.contracts import DataProvenance, LocationInput, WeatherResult

logger = logging.getLogger(__name__)


class WeatherModule:
    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    async def fetch_weather(self, location: LocationInput) -> WeatherResult:
        params = {
            "latitude": location.latitude,
            "longitude": location.longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation",
            "daily": "precipitation_sum",
            "forecast_days": 1,
            "timezone": "auto",
        }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(self.BASE_URL, params=params)
                resp.raise_for_status()
                data = resp.json()

            if not isinstance(data, dict):
                raise ValueError("Open-Meteo returned an invalid response.")
            current = data.get("current")
            daily = data.get("daily")
            if not isinstance(current, dict) or not isinstance(daily, dict):
                raise ValueError("Open-Meteo returned an incomplete response.")
            precipitation = daily.get("precipitation_sum")
            if not isinstance(precipitation, list):
                raise ValueError("Open-Meteo returned an incomplete response.")
            daily_rain = precipitation[0] if precipitation else None
            temp = current.get("temperature_2m")
            humidity = current.get("relative_humidity_2m")
            if temp is None and humidity is None and daily_rain is None:
                raise ValueError("Open-Meteo returned no usable weather values.")

            risks = []
            if temp is not None and temp >= 35:
                risks.append("Possible heat stress conditions (temperature >= 35°C)")
            if temp is not None and temp <= 4:
                risks.append("Possible frost/cold stress conditions (temperature <= 4°C)")
            if daily_rain is not None and daily_rain >= 50:
                risks.append("Possible heavy rainfall / waterlogging risk")
            if humidity is not None and humidity >= 85:
                risks.append("Elevated humidity may increase fungal disease susceptibility")

            return WeatherResult(
                provenance=DataProvenance.LIVE_API,
                temperature_c=temp,
                rainfall_mm_24h=daily_rain,
                humidity_percent=humidity,
                risk_indicators=risks,
                source_name="Open-Meteo Forecast API",
                note="Rainfall is the Open-Meteo forecast total for the local day.",
            )
        except (httpx.HTTPError, ValueError, TypeError, KeyError) as exc:
            logger.warning("Open-Meteo weather lookup failed: %s", exc)
            return WeatherResult(
                provenance=DataProvenance.UNAVAILABLE,
                note="Live weather lookup failed; climate assessment is incomplete.",
            )