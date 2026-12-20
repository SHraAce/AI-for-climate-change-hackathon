# backend/modules/aquasense_module.py
from typing import Optional
from backend.schemas.contracts import AquaSenseResult, DataProvenance, RiskLevel, SoilInput, WeatherResult

class AquaSenseModule:
    def evaluate(
        self,
        weather: Optional[WeatherResult],
        soil: Optional[SoilInput],
        water_availability: Optional[str],
    ) -> AquaSenseResult:
        guidance, limitations = [], []
        risk = RiskLevel.UNDETERMINED
        irrigation_needed = None

        if weather and weather.rainfall_mm_24h is not None:
            if weather.rainfall_mm_24h >= 15:
                irrigation_needed = False
                risk = RiskLevel.LOW
                guidance.append(f"Recent/expected rainfall ({weather.rainfall_mm_24h} mm) may reduce immediate irrigation need.")
            elif weather.rainfall_mm_24h < 2 and water_availability == "scarce":
                irrigation_needed = True
                risk = RiskLevel.HIGH
                guidance.append("Low rainfall combined with scarce water availability; prioritize drip or targeted root-zone irrigation.")
            else:
                guidance.append("Monitor topsoil moisture before scheduling irrigation.")
        else:
            limitations.append("Rainfall data unavailable; cannot confirm irrigation schedule.")

        if not soil or soil.moisture_percent is None:
            limitations.append("Soil moisture sensor reading not provided.")

        return AquaSenseResult(
            provenance=DataProvenance.RULE_BASED,
            irrigation_needed=irrigation_needed,
            guidance=guidance,
            water_stress_risk=risk,
            limitations=limitations,
        )