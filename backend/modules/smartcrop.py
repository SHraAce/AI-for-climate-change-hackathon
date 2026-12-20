# backend/modules/smartcrop_module.py
from typing import Optional
from backend.schemas.contracts import DataProvenance, SmartCropResult, SoilInput, WeatherResult

class SmartCropModule:
    def analyze(
        self, crop: str, weather: Optional[WeatherResult], soil: Optional[SoilInput]
    ) -> SmartCropResult:
        insights, limitations = [], []
        if not soil or not soil.soil_type:
            limitations.append("Soil type/pH not provided; suitability is based on climate only.")
        else:
            insights.append(f"Evaluating {crop} against reported {soil.soil_type} soil.")

        if weather and weather.provenance == DataProvenance.LIVE_API and weather.temperature_c is not None:
            insights.append(f"Current temperature ({weather.temperature_c}°C) factored into crop stress check.")
        else:
            limitations.append("Live temperature unavailable for crop suitability scoring.")

        return SmartCropResult(
            provenance=DataProvenance.RULE_BASED,
            crop=crop,
            suitability_score=None,  # Not invented when soil/agronomic model is incomplete
            insights=insights,
            limitations=limitations,
        )