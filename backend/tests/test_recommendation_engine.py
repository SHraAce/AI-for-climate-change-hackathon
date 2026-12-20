import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from backend.database.database import Base
from backend.database.models import Farm, FarmerProfile, RecommendationHistory
from backend.engine.recommendation_engine import RecommendationEngine
from backend.modules.rag_context import RAGContextProvider
from backend.schemas.contracts import (
    DataProvenance,
    DiseaseResult,
    LocationInput,
    RiskLevel,
    WeatherResult,
)


class RecommendationEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = RecommendationEngine()
        self.location = LocationInput(latitude=27.7, longitude=85.3)

    def test_partial_inputs_do_not_create_verified_risks(self):
        result = self.engine.synthesize(location=self.location)

        self.assertEqual(result.overall_risk, RiskLevel.UNDETERMINED)
        self.assertEqual(result.climate_risks, [])
        self.assertEqual(result.disease_insights, [])
        self.assertTrue(result.uncertainty_and_limitations)

    def test_weather_risk_is_reported_as_possible(self):
        weather = WeatherResult(
            provenance=DataProvenance.LIVE_API,
            temperature_c=36,
            risk_indicators=["Possible heat stress conditions"],
        )

        result = self.engine.synthesize(location=self.location, weather=weather)

        self.assertEqual(result.overall_risk, RiskLevel.MODERATE)
        self.assertEqual(result.climate_risks[0].certainty, "possible")

    def test_disease_prediction_is_not_called_a_confirmed_diagnosis(self):
        disease = DiseaseResult(
            provenance=DataProvenance.MODEL_PREDICTION,
            detected_label="leaf spot",
            confidence=0.88,
            model_available=True,
        )

        result = self.engine.synthesize(location=self.location, disease=disease)

        self.assertEqual(result.overall_risk, RiskLevel.HIGH)
        self.assertIn("possible", result.disease_insights[0])
        self.assertIn("not a confirmed diagnosis", result.disease_insights[0])


class RAGContextProviderTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)

    def tearDown(self):
        Base.metadata.drop_all(bind=self.engine)
        self.engine.dispose()

    def test_retrieves_recent_recommendations_for_the_selected_farmer(self):
        with Session(self.engine) as db:
            farmer = FarmerProfile(name="Test farmer")
            db.add(farmer)
            db.flush()
            farm = Farm(
                farmer_id=farmer.id,
                name="Test farm",
                latitude=27.7,
                longitude=85.3,
            )
            db.add(farm)
            db.flush()
            db.add(
                RecommendationHistory(
                    farm_id=farm.id,
                    crop_name="Rice",
                    recommendation_json={"summary": "Check soil moisture."},
                )
            )
            db.commit()

            context, sources = RAGContextProvider().retrieve(db, farmer.id)

        self.assertEqual(
            context["recent_saved_recommendations"][0]["recommendation"]["summary"],
            "Check soil moisture.",
        )
        self.assertTrue(sources)


if __name__ == "__main__":
    unittest.main()
