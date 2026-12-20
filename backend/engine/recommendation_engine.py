from typing import Optional

from backend.schemas.contracts import (
    AquaSenseResult,
    ClimateRisk,
    DataProvenance,
    DiseaseResult,
    LocationInput,
    RiskLevel,
    SmartCropResult,
    StructuredRecommendation,
    WeatherResult,
)


class RecommendationEngine:
    """Combine independent module outputs without treating missing data as facts."""

    def synthesize(
        self,
        location: LocationInput,
        selected_crop: Optional[str] = None,
        weather: Optional[WeatherResult] = None,
        crop_analysis: Optional[SmartCropResult] = None,
        irrigation: Optional[AquaSenseResult] = None,
        disease: Optional[DiseaseResult] = None,
    ) -> StructuredRecommendation:
        climate_risks: list[ClimateRisk] = []
        crop_insights: list[str] = []
        irrigation_guidance: list[str] = []
        disease_insights: list[str] = []
        next_steps: list[str] = []
        limitations: list[str] = []
        data_sources: dict[str, str] = {}
        risk_signals: list[RiskLevel] = []

        if weather and weather.provenance == DataProvenance.LIVE_API:
            data_sources["weather"] = f"{weather.source_name} ({weather.provenance.value})"
            for indicator in weather.risk_indicators:
                climate_risks.append(ClimateRisk(indicator=indicator, certainty="possible"))
                risk_signals.append(RiskLevel.MODERATE)
        else:
            data_sources["weather"] = "unavailable"
            limitations.append(
                weather.note
                if weather and weather.note
                else "Live weather data was unavailable; climate risk assessment is incomplete."
            )

        if crop_analysis:
            data_sources["smartcrop"] = crop_analysis.provenance.value
            crop_insights.extend(crop_analysis.insights)
            limitations.extend(crop_analysis.limitations)
            if crop_analysis.suitability_score is None:
                limitations.append("No crop suitability score is available from the current analysis.")
        elif selected_crop:
            limitations.append(f"No SmartCrop module output was provided for {selected_crop}.")

        if irrigation:
            data_sources["aquasense"] = irrigation.provenance.value
            irrigation_guidance.extend(irrigation.guidance)
            limitations.extend(irrigation.limitations)
            if irrigation.water_stress_risk != RiskLevel.UNDETERMINED:
                risk_signals.append(irrigation.water_stress_risk)
        else:
            limitations.append("Irrigation module output was unavailable.")

        if disease:
            data_sources["computer_vision"] = disease.provenance.value
            if (
                disease.provenance == DataProvenance.MODEL_PREDICTION
                and disease.detected_label
            ):
                confidence = disease.confidence
                confidence_text = (
                    f"{confidence * 100:.1f}% confidence"
                    if confidence is not None
                    else "confidence unavailable"
                )
                disease_insights.append(
                    f"The model indicates possible '{disease.detected_label}' "
                    f"({confidence_text}); this is not a confirmed diagnosis."
                )
                if confidence is not None and confidence >= 0.75:
                    risk_signals.append(RiskLevel.HIGH)
                next_steps.append(
                    "Inspect the affected plant and seek local agronomy advice before treatment."
                )
            elif disease.note:
                limitations.append(disease.note)
            else:
                limitations.append("Disease detection did not return a usable model prediction.")
        else:
            data_sources["computer_vision"] = "not_requested"
            limitations.append("No crop image was analyzed for disease symptoms.")

        if RiskLevel.HIGH in risk_signals:
            overall_risk = RiskLevel.HIGH
        elif RiskLevel.MODERATE in risk_signals:
            overall_risk = RiskLevel.MODERATE
        elif RiskLevel.LOW in risk_signals:
            overall_risk = RiskLevel.LOW
        else:
            overall_risk = RiskLevel.UNDETERMINED

        if not crop_insights and selected_crop:
            next_steps.append(
                "Provide soil information and consult local crop guidance for a more specific assessment."
            )
        if not irrigation_guidance:
            next_steps.append(
                "Check soil moisture and local water availability before scheduling irrigation."
            )
        if not disease_insights and not disease:
            next_steps.append("Upload a clear crop leaf photo if you want an optional disease screening.")

        crop_label = selected_crop or "unspecified crop"
        summary = (
            f"Advisory for {crop_label} at "
            f"({location.latitude:.3f}, {location.longitude:.3f}). "
            f"Overall evidenced risk: {overall_risk.value}."
        )

        return StructuredRecommendation(
            summary=summary,
            overall_risk=overall_risk,
            climate_risks=climate_risks,
            crop_insights=crop_insights,
            irrigation_guidance=irrigation_guidance,
            disease_insights=disease_insights,
            suggested_next_steps=next_steps,
            data_sources=data_sources,
            uncertainty_and_limitations=limitations,
        )
    def recommend_from_climate(
        self, location_name: str, agro_zone: str, risks: list[dict], crop: str | None = None
    ) -> dict:
        recommendations = []
        implications = []
        high_or_mod = [r for r in risks if r.get("level") in ("high", "moderate")]

        for r in high_or_mod:
            rtype, level = r["type"], r["level"]
            if rtype == "heavy_rainfall":
                implications.append(f"Potential waterlogging and nutrient leaching ({level} rainfall risk).")
                recommendations.append("Inspect and clear field drainage channels before the heaviest forecast rain.")
                recommendations.append("Consider delaying fertilizer application and pausing scheduled irrigation.")
            elif rtype == "dry_spell":
                implications.append(f"Extended dry-spell risk ({level}) may increase crop water demand.")
                recommendations.append("Check root-zone soil moisture and consider mulching to conserve moisture.")
            elif rtype == "high_temperature":
                implications.append(f"Potential heat stress ({level}) during peak afternoon hours.")
                recommendations.append("Irrigate during early morning or late evening to reduce evaporation losses.")
            elif rtype == "low_temperature":
                implications.append(f"Cold or frost injury possible ({level}) for sensitive seedlings.")
                recommendations.append("Consider protective mulching or temporary plastic tunnels for nursery beds.")
            elif rtype == "wind":
                implications.append(f"Strong wind risk ({level}) may affect tall crops and spraying accuracy.")
                recommendations.append("Stake tall plants/trellises and avoid pesticide or foliar spraying during windy periods.")

        if not recommendations:
            recommendations.append("No immediate severe weather risks detected; continue routine crop scouting and soil moisture checks.")

        return {
            "location": location_name,
            "agro_zone": agro_zone,
            "crop": crop,
            "implications": implications,
            "recommendations": recommendations,
            "disclaimer": "Generated from short-term Open-Meteo forecast using rule-based heuristics; verify locally before major field actions.",
        }
