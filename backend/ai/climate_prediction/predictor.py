# backend/ai/climate_predict/predictor.py
from typing import Any, Dict, List, Optional
from backend.ai.climate_prediction.model import BaseClimateModel, RuleBasedClimateModel
from backend.ai.climate_prediction.preprocessing import (
    extract_ml_features,
    preprocess_daily_forecast,
)

class ClimatePredictor:
    def __init__(self, model: Optional[BaseClimateModel] = None):
        self.model = model or RuleBasedClimateModel()

    def run_analysis(
        self, daily_records: List[Dict[str, Any]], agro_zone: str = "unknown", crop: Optional[str] = None
    ) -> Dict[str, Any]:
        df, limitations = preprocess_daily_forecast(daily_records)
        risks = self.model.predict_risks(df, agro_zone=agro_zone, crop=crop)
        features = extract_ml_features(df, agro_zone=agro_zone)

        temp_trend = "stable"
        if len(df) >= 2 and df["temp_max_c"].notna().sum() >= 2:
            delta = float(df["temp_max_c"].dropna().iloc[-1] - df["temp_max_c"].dropna().iloc[0])
            if delta >= 3.0:
                temp_trend = "warming"
            elif delta <= -3.0:
                temp_trend = "cooling"

        return {
            "methodology": self.model.model_type,
            "agro_zone": agro_zone,
            "indicators": {
                "temp_trend_7d": temp_trend,
                "total_forecast_rain_mm": round(features.get("total_precip_mm") or 0.0, 1),
                "max_wind_kmh": round(features.get("max_wind_kmh") or 0.0, 1),
            },
            "risks": risks,
            "limitations": limitations,
        }