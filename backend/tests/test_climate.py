import pytest
import asyncio
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.ai.climate_prediction.predictor import ClimatePredictor
from backend.database.database import Base, get_db
from backend.engine.recommendation_engine import RecommendationEngine
from backend.schemas.contracts import (
    ChatResult,
    DataProvenance,
    DiseaseResult,
    LocationInput,
    WeatherResult,
)
from backend.services.weather_services import (
    InvalidLocationError,
    WeatherProviderError,
    WeatherService,
    WeatherServiceError,
)


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    test_session = sessionmaker(bind=test_engine)

    def override_get_db():
        with test_session() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    try:
        yield test_client
    finally:
        test_client.close()
        app.dependency_overrides.pop(get_db, None)
        test_engine.dispose()

MOCK_DAILY = [
    {"date": f"2026-07-0{i}", "temp_max_c": 36.0, "temp_min_c": 24.0, "precipitation_sum_mm": 60.0 if i == 1 else 5.0, "precipitation_probability_max": 90, "wind_speed_max_kmh": 22.0, "condition": "Heavy rain"}
    for i in range(1, 8)
]

def test_rainfall_and_temp_risk_classification():
    predictor = ClimatePredictor()
    res = predictor.run_analysis(MOCK_DAILY, agro_zone="terai", crop="Rice")
    risks = {r["type"]: r["level"] for r in res["risks"]}
    assert risks["heavy_rainfall"] == "high"
    assert risks["high_temperature"] == "high"
    assert risks["low_temperature"] == "low"

def test_dry_spell_classification():
    dry_week = [
        {"date": f"2026-04-0{i}", "temp_max_c": 37.0, "temp_min_c": 20.0, "precipitation_sum_mm": 0.0, "precipitation_probability_max": 5, "wind_speed_max_kmh": 15.0}
        for i in range(1, 8)
    ]
    res = ClimatePredictor().run_analysis(dry_week, agro_zone="terai")
    risks = {r["type"]: r["level"] for r in res["risks"]}
    assert risks["dry_spell"] == "high"

def test_missing_weather_returns_insufficient_data():
    res = ClimatePredictor().run_analysis([], agro_zone="hill")
    for r in res["risks"]:
        assert r["level"] == "insufficient_data"

def test_recommendation_engine_integration():
    engine = RecommendationEngine()
    rec = engine.recommend_from_climate(
        location_name="Chitwan", agro_zone="terai",
        risks=[{"type": "heavy_rainfall", "level": "high"}], crop="Rice"
    )
    assert any("drainage" in item.lower() for item in rec["recommendations"])

def test_climate_status_endpoint_is_registered(client):
    response = client.get("/api/climate/status")

    assert response.status_code == 200
    assert response.json()["module"] == "ClimatePredict AI"

def test_invalid_location_returns_400(client):
    with patch("backend.api.climate_routes.weather_service.resolve_location", side_effect=InvalidLocationError("Location not found")):
        resp = client.get("/api/climate/current?location=InvalidPlaceXYZ")
        assert resp.status_code == 400


def test_weather_provider_failure_returns_bad_gateway(client):
    with patch(
        "backend.api.climate_routes.weather_service.resolve_location",
        new=AsyncMock(return_value={"name": "Chitwan", "latitude": 27.7, "longitude": 84.4}),
    ), patch(
        "backend.api.climate_routes.weather_service.get_current_weather",
        side_effect=WeatherProviderError("Open-Meteo API request timed out."),
    ):
        response = client.get("/api/climate/current?location=Chitwan")

    assert response.status_code == 502
    assert response.json()["error"] == "Open-Meteo API request timed out."


def test_weather_query_validation_rejects_invalid_coordinates_and_dates(client):
    coordinate_response = client.get("/api/climate/current?lat=91&lon=0")
    partial_coordinate_response = client.get("/api/climate/current?lat=27.7")
    date_response = client.get(
        "/api/climate/historical?location=Chitwan&start_date=not-a-date&end_date=2026-01-01"
    )
    reversed_date_response = client.get(
        "/api/climate/historical?location=Chitwan&start_date=2026-01-02&end_date=2026-01-01"
    )

    assert coordinate_response.status_code == 422
    assert partial_coordinate_response.status_code == 400
    assert date_response.status_code == 422
    assert reversed_date_response.status_code == 422


def test_climate_get_routes_return_expected_shapes(client):
    location = {
        "name": "Chitwan",
        "latitude": 27.6766,
        "longitude": 84.4359,
        "elevation": 208,
        "agro_zone": "terai",
    }
    daily = {
        "data_type": "short_term_forecast",
        "source": "Open-Meteo Forecast API",
        "fetched_at": "2026-07-01T00:00:00Z",
        "agro_zone": "terai",
        "daily": MOCK_DAILY,
    }
    current = {
        "current": {
            "temperature_c": 31.0,
            "humidity_percent": 70,
            "precipitation_mm": 1.0,
            "weather_code": 1,
            "condition": "Mainly clear",
        }
    }
    hourly = {"hourly": [{"time": "2026-07-01T01:00", "temperature_c": 29.0}]}
    historical = {
        "daily": {
            "time": ["2026-06-01"],
            "temperature_2m_max": [30.0],
        }
    }

    with patch(
        "backend.api.climate_routes.weather_service.resolve_location",
        new=AsyncMock(return_value=location),
    ), patch(
        "backend.api.climate_routes.weather_service.get_current_weather",
        new=AsyncMock(return_value=current),
    ), patch(
        "backend.api.climate_routes.weather_service.get_daily_forecast",
        new=AsyncMock(return_value=daily),
    ), patch(
        "backend.api.climate_routes.weather_service.get_hourly_forecast",
        new=AsyncMock(return_value=hourly),
    ), patch(
        "backend.api.climate_routes.weather_service.get_historical_weather",
        new=AsyncMock(return_value=historical),
    ):
        current_response = client.get("/api/climate/current?location=Chitwan")
        forecast_response = client.get("/api/climate/forecast?location=Chitwan&days=7")
        hourly_response = client.get("/api/climate/hourly?location=Chitwan&hours=24")
        historical_response = client.get(
            "/api/climate/historical?location=Chitwan&start_date=2026-06-01&end_date=2026-06-01"
        )
        risks_response = client.get("/api/climate/risks?location=Chitwan&crop=Rice")

    assert current_response.json()["current"]["temperature_c"] == 31.0
    assert len(forecast_response.json()["daily"]) == 7
    assert hourly_response.json()["hourly"][0]["temperature_c"] == 29.0
    assert historical_response.json()["daily"]["time"] == ["2026-06-01"]
    assert len(risks_response.json()["risks"]) == 5


def test_cors_preflight_allows_only_required_methods_without_credentials(client):
    response = client.options(
        "/api/climate/status",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "GET" in response.headers["access-control-allow-methods"]
    assert "POST" in response.headers["access-control-allow-methods"]
    assert "access-control-allow-credentials" not in response.headers


def test_chat_and_image_routes_return_backend_results(client):
    chat_result = ChatResult(
        response="Check soil moisture before irrigating.",
        provenance=DataProvenance.UNAVAILABLE,
        data_sources=["current advisory supplied with the chat request"],
        note="Ollama is unavailable.",
    )
    disease_result = DiseaseResult(
        provenance=DataProvenance.UNAVAILABLE,
        model_available=False,
        note="No trained model is configured.",
    )
    with patch(
        "backend.api.routes.rag_context_provider.retrieve",
        return_value=({"current_advisory": {"crop": "Rice"}}, ["current advisory"]),
    ), patch(
        "backend.api.routes.krishigpt_module.explain",
        new=AsyncMock(return_value=chat_result),
    ), patch(
        "backend.api.routes.cv_module.predict",
        return_value=disease_result,
    ):
        chat_response = client.post(
            "/api/v1/chat",
            json={"message": "Should I irrigate?", "context": {"crop": "Rice"}},
        )
        disease_response = client.post(
            "/api/v1/disease/detect",
            files={"file": ("leaf.png", b"test image", "image/png")},
        )

    assert chat_response.status_code == 200
    assert chat_response.json()["data"]["response"] == chat_result.response
    assert chat_response.json()["data"]["data_sources"] == ["current advisory"]
    assert disease_response.status_code == 200
    assert disease_response.json()["data"]["model_available"] is False


def test_recommendation_route_combines_rule_based_modules(client):
    weather = WeatherResult(
        provenance=DataProvenance.LIVE_API,
        temperature_c=31.0,
        rainfall_mm_24h=0.0,
        humidity_percent=65.0,
        risk_indicators=["Possible heat stress"],
    )
    with patch(
        "backend.api.routes.weather_module.fetch_weather",
        new=AsyncMock(return_value=weather),
    ):
        response = client.post(
            "/api/v1/recommendations",
            json={
                "location": {"latitude": 27.7, "longitude": 84.4},
                "selected_crop": "Rice",
                "soil": {"soil_type": "loam", "ph": 6.5, "moisture_percent": 30},
                "water_availability": "limited",
            },
        )

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["data_sources"]["smartcrop"] == "rule_based"
    assert data["data_sources"]["aquasense"] == "rule_based"
    assert data["overall_risk"] == "moderate"
    assert data["uncertainty_and_limitations"]


def test_analyze_endpoint_and_external_failure(client):
    with patch("backend.api.climate_routes.weather_service.get_current_weather", new=AsyncMock(return_value={"current": {"temperature_c": 33, "humidity_percent": 75, "precipitation_mm": 0, "wind_speed_kmh": 12, "condition": "Clear"}})), \
         patch("backend.api.climate_routes.weather_service.get_daily_forecast", new=AsyncMock(return_value={"source": "Open-Meteo", "fetched_at": "2026-07-01T00:00:00Z", "agro_zone": "terai", "daily": MOCK_DAILY})):
        resp = client.post("/api/climate/analyze", json={"location": "Chitwan", "crop": "Rice"})
        assert resp.status_code == 200
        body = resp.json()
        assert "analysis" in body and "recommendations" in body and "metadata" in body

    with patch("backend.api.climate_routes.weather_service.get_current_weather", side_effect=WeatherServiceError("API timeout")):
        resp = client.post("/api/climate/analyze", json={"location": "Chitwan"})
        assert resp.status_code == 502


def test_missing_precipitation_is_not_counted_as_dry_days():
    mixed_week = [
        {"temp_max_c": 37.0, "precipitation_sum_mm": 0.0},
        {"temp_max_c": 37.0, "precipitation_sum_mm": 0.0},
        {"temp_max_c": 37.0, "precipitation_sum_mm": 0.0},
        {"temp_max_c": 37.0, "precipitation_sum_mm": 8.0},
        {"temp_max_c": 37.0, "precipitation_sum_mm": 0.0},
        {"temp_max_c": 37.0, "precipitation_sum_mm": 0.0},
        {"temp_max_c": 37.0, "precipitation_sum_mm": 8.0},
    ]

    result = ClimatePredictor().run_analysis(mixed_week, agro_zone="terai")
    dry_spell = next(risk for risk in result["risks"] if risk["type"] == "dry_spell")

    assert dry_spell["level"] == "low"
    assert dry_spell["evidence"]["max_consecutive_dry_days"] == 3


def test_short_forecast_arrays_return_missing_values_instead_of_crashing():
    service = WeatherService()
    service._fetch_json = AsyncMock(return_value={
        "daily": {
            "time": ["2026-07-01", "2026-07-02"],
            "temperature_2m_max": [30.0],
        },
        "elevation": 100,
    })

    result = asyncio.run(service.get_daily_forecast(27.7, 85.3, days=2))

    assert result["daily"][0]["temp_max_c"] == 30.0
    assert result["daily"][1]["temp_max_c"] is None


def test_location_resolution_does_not_fall_back_to_another_country():
    service = WeatherService()
    service._fetch_json = AsyncMock(return_value={
        "results": [
            {
                "name": "Chitwan",
                "country_code": "US",
                "latitude": 40.0,
                "longitude": -100.0,
            }
        ]
    })

    with pytest.raises(WeatherServiceError, match="could not be geocoded"):
        asyncio.run(service.resolve_location("ExampleTown"))


def test_location_resolution_rejects_malformed_provider_results():
    service = WeatherService()
    service._fetch_json = AsyncMock(return_value={"results": [None]})

    with pytest.raises(WeatherProviderError, match="invalid geocoding response"):
        asyncio.run(service.resolve_location("ExampleTown"))


def test_cv_rejects_oversized_images_before_decoding():
    from backend.modules.cv_module import ComputerVisionModule

    class ImageStub:
        format = "JPEG"
        size = (5000, 5000)

        def __enter__(self):
            return self

        def __exit__(self, exception_type, exception, traceback):
            return exception_type is None and exception is None and traceback is None

        def verify(self):
            return None

        def convert(self, mode):
            raise AssertionError(f"Unexpected image conversion to {mode}.")

    with patch("backend.modules.cv_module.Image.open", return_value=ImageStub()):
        with pytest.raises(ValueError, match="dimensions"):
            ComputerVisionModule().predict(b"image bytes")


def test_weather_module_handles_non_object_upstream_json():
    from types import SimpleNamespace

    from backend.modules.weather_module import WeatherModule

    response = SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: [],
    )
    client = AsyncMock()
    client.__aenter__.return_value = client
    client.get.return_value = response

    with patch("backend.modules.weather_module.httpx.AsyncClient", return_value=client):
        result = asyncio.run(
            WeatherModule().fetch_weather(LocationInput(latitude=27.7, longitude=85.3))
        )

    assert result.provenance.value == "unavailable"
    assert result.note


def test_krishigpt_handles_non_object_upstream_json():
    from types import SimpleNamespace

    from backend.modules.krishi import KrishiGPTModule

    response = SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: [],
    )
    client = AsyncMock()
    client.__aenter__.return_value = client
    client.post.return_value = response

    with patch("backend.modules.krishi.httpx.AsyncClient", return_value=client):
        result = asyncio.run(KrishiGPTModule().explain("What should I do?"))

    assert result.provenance.value == "unavailable"
    assert "currently unavailable" in result.response