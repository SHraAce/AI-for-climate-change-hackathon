from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from backend.ai.climate_prediction.predictor import ClimatePredictor
from backend.database.database import get_db
from backend.database.models import ClimateRecord
from backend.engine.recommendation_engine import RecommendationEngine
from backend.services.weather_services import (
    InvalidLocationError,
    WeatherService,
    WeatherServiceError,
)

climate_router = APIRouter(prefix="/api/climate", tags=["ClimatePredict AI"])
weather_service = WeatherService()
predictor = ClimatePredictor()
rec_engine = RecommendationEngine()


def _weather_http_exception(exc: WeatherServiceError) -> HTTPException:
    status_code = 400 if isinstance(exc, InvalidLocationError) else 502
    return HTTPException(status_code=status_code, detail=str(exc))


class ClimateAnalyzeRequest(BaseModel):
    location: Optional[str] = Field(
        None, json_schema_extra={"example": "Chitwan"}
    )
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    crop: Optional[str] = Field(None, json_schema_extra={"example": "Rice"})

@climate_router.get("/status")
async def climate_status():
    return {
        "module": "ClimatePredict AI",
        "status": "operational",
        "methodology": "rule_based_weather_risk_analysis",
        "weather_provider": "Open-Meteo (Forecast & ERA5 Archive)",
    }

@climate_router.get("/current")
async def get_current(
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
):
    try:
        loc = await weather_service.resolve_location(location, lat, lon)
        data = await weather_service.get_current_weather(loc["latitude"], loc["longitude"])
        return {"location": loc, **data}
    except WeatherServiceError as exc:
        raise _weather_http_exception(exc) from exc

@climate_router.get("/forecast")
async def get_forecast(
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
    days: int = Query(7, ge=1, le=14),
):
    try:
        loc = await weather_service.resolve_location(location, lat, lon)
        data = await weather_service.get_daily_forecast(loc["latitude"], loc["longitude"], days=days)
        return {"location": loc, **data}
    except WeatherServiceError as exc:
        raise _weather_http_exception(exc) from exc

@climate_router.get("/hourly")
async def get_hourly(
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
    hours: int = Query(48, ge=6, le=72),
):
    try:
        loc = await weather_service.resolve_location(location, lat, lon)
        data = await weather_service.get_hourly_forecast(loc["latitude"], loc["longitude"], hours=hours)
        return {"location": loc, **data}
    except WeatherServiceError as exc:
        raise _weather_http_exception(exc) from exc

@climate_router.get("/historical")
async def get_historical(
    start_date: date,
    end_date: date,
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
):
    if start_date > end_date:
        raise HTTPException(status_code=422, detail="Start date must be on or before end date.")
    try:
        loc = await weather_service.resolve_location(location, lat, lon)
        data = await weather_service.get_historical_weather(
            loc["latitude"],
            loc["longitude"],
            start_date.isoformat(),
            end_date.isoformat(),
        )
        return {"location": loc, **data}
    except WeatherServiceError as exc:
        raise _weather_http_exception(exc) from exc

@climate_router.get("/risks")
async def get_risks(
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
    crop: Optional[str] = Query(None),
):
    try:
        loc = await weather_service.resolve_location(location, lat, lon)
        forecast = await weather_service.get_daily_forecast(loc["latitude"], loc["longitude"], days=7)
        zone = loc["agro_zone"] if loc["agro_zone"] != "unknown" else forecast["agro_zone"]
        analysis = predictor.run_analysis(forecast["daily"], agro_zone=zone, crop=crop)
        return {"location": loc, "source": forecast["source"], "fetched_at": forecast["fetched_at"], **analysis}
    except WeatherServiceError as exc:
        raise _weather_http_exception(exc) from exc

@climate_router.post("/analyze")
async def analyze_climate(req: ClimateAnalyzeRequest, db: Session = Depends(get_db)):
    try:
        loc = await weather_service.resolve_location(req.location, req.latitude, req.longitude)
        current = await weather_service.get_current_weather(loc["latitude"], loc["longitude"])
        forecast = await weather_service.get_daily_forecast(loc["latitude"], loc["longitude"], days=7)
        zone = loc["agro_zone"] if loc["agro_zone"] != "unknown" else forecast["agro_zone"]

        analysis = predictor.run_analysis(forecast["daily"], agro_zone=zone, crop=req.crop)
        recommendations = rec_engine.recommend_from_climate(
            location_name=loc["name"], agro_zone=zone, risks=analysis["risks"], crop=req.crop
        )

        # Persist summary snapshot to SQLite (avoids storing noisy hourly rows)
        curr = current["current"]
        db.add(ClimateRecord(
            location_name=loc["name"],
            latitude=loc["latitude"],
            longitude=loc["longitude"],
            agro_zone=zone,
            temperature_c=curr.get("temperature_c"),
            rainfall_mm=curr.get("precipitation_mm"),
            humidity_percent=curr.get("humidity_percent"),
            wind_speed_kmh=curr.get("wind_speed_kmh"),
            risk_assessment=analysis["risks"],
            data_source=forecast["source"],
        ))
        try:
            db.commit()
        except SQLAlchemyError as exc:
            db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Unable to save the climate analysis.",
            ) from exc

        return {
            "location": {**loc, "agro_zone": zone},
            "current": current["current"],
            "daily_forecast": forecast["daily"],
            "analysis": analysis,
            "recommendations": recommendations,
            "metadata": {
                "data_source": forecast["source"],
                "data_type": "short_term_forecast_7d",
                "fetched_at": forecast["fetched_at"],
                "methodology": analysis["methodology"],
                "limitations": analysis["limitations"],
            },
        }
    except WeatherServiceError as exc:
        raise _weather_http_exception(exc) from exc