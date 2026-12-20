from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

class DataProvenance(str, Enum):
    LIVE_API = "live_api"
    MODEL_PREDICTION = "model_prediction"
    RULE_BASED = "rule_based"
    DEMONSTRATION = "demonstration"
    UNAVAILABLE = "unavailable"

class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    UNDETERMINED = "undetermined"

class LocationInput(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    region_name: Optional[str] = None

class SoilInput(BaseModel):
    soil_type: Optional[str] = None
    ph: Optional[float] = Field(None, ge=0, le=14)
    moisture_percent: Optional[float] = Field(None, ge=0, le=100)

class WeatherResult(BaseModel):
    provenance: DataProvenance
    temperature_c: Optional[float] = None
    rainfall_mm_24h: Optional[float] = None
    humidity_percent: Optional[float] = None
    risk_indicators: List[str] = Field(default_factory=list)
    source_name: str = "Open-Meteo"
    note: Optional[str] = None


class ClimateRisk(BaseModel):
    indicator: str
    certainty: Literal["possible", "likely", "confirmed", "undetermined"]


class DiseaseResult(BaseModel):
    provenance: DataProvenance
    detected_label: Optional[str] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    model_available: bool = False
    note: Optional[str] = None

class SmartCropResult(BaseModel):
    provenance: DataProvenance
    crop: str
    suitability_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    insights: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)

class AquaSenseResult(BaseModel):
    provenance: DataProvenance
    irrigation_needed: Optional[bool] = None
    guidance: List[str] = Field(default_factory=list)
    water_stress_risk: RiskLevel = RiskLevel.UNDETERMINED
    limitations: List[str] = Field(default_factory=list)

class RecommendationRequest(BaseModel):
    farm_id: Optional[int] = Field(None, gt=0)
    location: LocationInput
    selected_crop: Optional[str] = None
    soil: Optional[SoilInput] = None
    water_availability: Optional[Literal["abundant", "limited", "scarce"]] = None
    disease_detection: Optional[DiseaseResult] = None
    include_gpt_explanation: bool = False


class StructuredRecommendation(BaseModel):
    summary: str
    overall_risk: RiskLevel
    climate_risks: List[ClimateRisk] = Field(default_factory=list)
    crop_insights: List[str] = Field(default_factory=list)
    irrigation_guidance: List[str] = Field(default_factory=list)
    disease_insights: List[str] = Field(default_factory=list)
    suggested_next_steps: List[str] = Field(default_factory=list)
    data_sources: Dict[str, str] = Field(default_factory=dict)
    uncertainty_and_limitations: List[str] = Field(default_factory=list)
    krishigpt_explanation: Optional[str] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    farmer_id: Optional[int] = Field(None, gt=0)
    context: Optional[Dict[str, Any]] = None


class ChatResult(BaseModel):
    response: str
    provenance: DataProvenance
    data_sources: List[str] = Field(default_factory=list)
    note: Optional[str] = None


class APIResponse(BaseModel):
    status: str = "success"
    data: Any
    error: Optional[str] = None