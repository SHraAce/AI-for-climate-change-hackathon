import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from backend.api.routes import weather_module
from backend.database.database import Base, get_db
from backend.database.models import ClimateRecord
from backend.main import app
from backend.schemas.contracts import DataProvenance, WeatherResult


class ApiRouteTests(unittest.TestCase):
    def setUp(self):
        test_engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.test_engine = test_engine
        self.addCleanup(test_engine.dispose)
        Base.metadata.create_all(bind=test_engine)
        session_factory = sessionmaker(bind=test_engine)

        def override_get_db():
            with session_factory() as db:
                yield db

        app.dependency_overrides[get_db] = override_get_db
        self.addCleanup(app.dependency_overrides.clear)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_partial_weather_returns_a_structured_recommendation(self):
        unavailable_weather = WeatherResult(
            provenance=DataProvenance.UNAVAILABLE,
            note="Weather service unavailable.",
        )
        with patch.object(
            weather_module,
            "fetch_weather",
            new=AsyncMock(return_value=unavailable_weather),
        ):
            response = self.client.post(
                "/api/v1/recommendations",
                json={
                    "location": {"latitude": 27.7, "longitude": 85.3},
                    "selected_crop": "Rice",
                },
            )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["data"]["overall_risk"], "undetermined")
        self.assertEqual(body["data"]["data_sources"]["weather"], "unavailable")
        self.assertTrue(body["data"]["uncertainty_and_limitations"])

    def test_climate_snapshot_is_read_only(self):
        weather = WeatherResult(
            provenance=DataProvenance.LIVE_API,
            temperature_c=22.5,
            rainfall_mm_24h=3.0,
            humidity_percent=70,
            risk_indicators=["Possible rainfall risk"],
        )
        with patch.object(
            weather_module,
            "fetch_weather",
            new=AsyncMock(return_value=weather),
        ):
            response = self.client.get(
                "/api/v1/climate?latitude=27.7&longitude=85.3"
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["temperature_c"], 22.5)
        with Session(self.test_engine) as db:
            self.assertEqual(db.query(ClimateRecord).count(), 0)

    def test_invalid_images_return_a_client_error(self):
        response = self.client.post(
            "/api/v1/disease/detect",
            files={"file": ("not-an-image.jpg", b"not an image", "image/jpeg")},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["status"], "error")


if __name__ == "__main__":
    unittest.main()
