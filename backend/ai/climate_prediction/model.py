# backend/ai/climate_predict/model.py
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import pandas as pd
from backend.ai.climate_prediction.risk_analyzer import AgriculturalRiskAnalyzer

class BaseClimateModel(ABC):
    model_type: str = "abstract"

    @abstractmethod
    def predict_risks(self, df: pd.DataFrame, agro_zone: str, crop: Optional[str] = None) -> List[Dict[str, Any]]:
        pass

class RuleBasedClimateModel(BaseClimateModel):
    """Explicitly identifies itself as rule-based weather-risk analysis (Phase 2)."""
    model_type: str = "rule_based_weather_risk_analysis"

    def __init__(self):
        self.analyzer = AgriculturalRiskAnalyzer()

    def predict_risks(self, df: pd.DataFrame, agro_zone: str, crop: Optional[str] = None) -> List[Dict[str, Any]]:
        return self.analyzer.analyze(df, agro_zone=agro_zone, crop=crop)