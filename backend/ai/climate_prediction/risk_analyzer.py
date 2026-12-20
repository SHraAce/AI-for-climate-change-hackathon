from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import pandas as pd

@dataclass
class RiskThresholds:
    heavy_rain_high_mm: float = 50.0        # Single-day heavy rain
    heavy_rain_mod_mm: float = 25.0
    rain_3day_accum_high_mm: float = 100.0
    dry_day_mm: float = 1.0                 # <1 mm considered dry
    dry_spell_mod_days: int = 5
    dry_spell_high_days: int = 7
    heat_high_c: float = 38.0               # Adjusted by zone below
    heat_mod_c: float = 34.0
    cold_high_c: float = 2.0                # Frost risk
    cold_mod_c: float = 7.0
    wind_high_kmh: float = 45.0
    wind_mod_kmh: float = 30.0

ZONE_TEMP_ADJUSTMENTS = {
    "terai": {"heat_high_c": 39.0, "heat_mod_c": 35.0, "cold_high_c": 5.0, "cold_mod_c": 9.0},
    "hill": {"heat_high_c": 34.0, "heat_mod_c": 30.0, "cold_high_c": 2.0, "cold_mod_c": 6.0},
    "himalayan": {"heat_high_c": 26.0, "heat_mod_c": 22.0, "cold_high_c": -2.0, "cold_mod_c": 3.0},
}

class AgriculturalRiskAnalyzer:
    """
    Transparent, configurable rule-based agricultural risk analyzer.
    NOTE: Thresholds are decision-support heuristics, NOT official DHM Nepal warnings.
    """

    def __init__(self, base_thresholds: Optional[RiskThresholds] = None):
        self.base_thresholds = base_thresholds or RiskThresholds()

    def _get_thresholds(self, agro_zone: str) -> RiskThresholds:
        t = RiskThresholds(**self.base_thresholds.__dict__)
        adj = ZONE_TEMP_ADJUSTMENTS.get(agro_zone, {})
        for k, v in adj.items():
            setattr(t, k, v)
        return t

    def analyze(
        self, df: pd.DataFrame, agro_zone: str = "unknown", crop: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        t = self._get_thresholds(agro_zone)
        return [
            self._heavy_rainfall_risk(df, t),
            self._dry_spell_risk(df, t),
            self._high_temp_risk(df, t, agro_zone, crop),
            self._low_temp_risk(df, t, agro_zone),
            self._wind_risk(df, t),
        ]

    def _heavy_rainfall_risk(self, df: pd.DataFrame, t: RiskThresholds) -> Dict[str, Any]:
        if df.empty or df["precipitation_sum_mm"].isna().all():
            return self._insufficient("heavy_rainfall", "Heavy Rainfall Risk", "Precipitation forecast data is missing.")
        max_rain = float(df["precipitation_sum_mm"].max())
        max_3day = float(df["precipitation_sum_mm"].rolling(3, min_periods=1).sum().max())
        max_prob = float(df["precipitation_probability_max"].max()) if df["precipitation_probability_max"].notna().any() else None

        if max_rain >= t.heavy_rain_high_mm or max_3day >= t.rain_3day_accum_high_mm:
            level = "high"
            summary = f"Peak daily rainfall forecast of {max_rain:.1f} mm (3-day max {max_3day:.1f} mm) indicates potential waterlogging, soil erosion, and field disruption."
        elif max_rain >= t.heavy_rain_mod_mm and (max_prob is None or max_prob >= 50):
            level = "moderate"
            summary = f"Moderate-to-heavy rainfall ({max_rain:.1f} mm/day) may saturate poorly drained soils."
        else:
            level = "low"
            summary = f"Forecast daily rainfall remains below {t.heavy_rain_mod_mm} mm (peak {max_rain:.1f} mm)."

        return {
            "type": "heavy_rainfall",
            "title": "Heavy Rainfall Risk",
            "level": level,
            "summary": summary,
            "evidence": {"max_daily_mm": round(max_rain, 1), "max_3day_mm": round(max_3day, 1), "max_prob_pct": max_prob},
        }

    def _dry_spell_risk(self, df: pd.DataFrame, t: RiskThresholds) -> Dict[str, Any]:
        rainfall = df["precipitation_sum_mm"] if "precipitation_sum_mm" in df else pd.Series(dtype=float)
        if df.empty or rainfall.notna().sum() < 3 or len(df) < 3:
            return self._insufficient("dry_spell", "Dry-Spell Risk", "At least 3 days of precipitation data are required to evaluate a dry spell.")
        dry_mask = rainfall.lt(t.dry_day_mm).fillna(False).tolist()
        dry_days = sum(dry_mask)
        longest_dry_spell = 0
        current_dry_spell = 0
        for is_dry in dry_mask:
            current_dry_spell = current_dry_spell + 1 if is_dry else 0
            longest_dry_spell = max(longest_dry_spell, current_dry_spell)
        max_temp = float(df["temp_max_c"].max()) if df["temp_max_c"].notna().any() else None

        if longest_dry_spell >= t.dry_spell_high_days and (max_temp is not None and max_temp >= t.heat_mod_c):
            level = "high"
            summary = f"{longest_dry_spell} consecutive dry days forecast with high temperatures ({max_temp:.1f}°C). Meteorological dry spell likely; not a confirmed agricultural drought without soil moisture verification."
        elif longest_dry_spell >= t.dry_spell_mod_days:
            level = "moderate"
            summary = f"{longest_dry_spell} consecutive dry days (<{t.dry_day_mm} mm/day) forecast. Monitor topsoil moisture; short-term dry spell only."
        else:
            level = "low"
            summary = f"No extended dry spell indicated (longest run: {longest_dry_spell} dry days in a {len(df)}-day window)."

        return {
            "type": "dry_spell",
            "title": "Dry-Spell Risk",
            "level": level,
            "summary": summary,
            "evidence": {
                "dry_days": dry_days,
                "max_consecutive_dry_days": longest_dry_spell,
                "window_days": len(df),
                "peak_temp_c": max_temp,
            },
        }

    def _high_temp_risk(self, df: pd.DataFrame, t: RiskThresholds, zone: str, crop: Optional[str]) -> Dict[str, Any]:
        if df.empty or df["temp_max_c"].isna().all():
            return self._insufficient("high_temperature", "High-Temperature Risk", "Maximum temperature data is missing.")
        peak = float(df["temp_max_c"].max())
        hot_days = int((df["temp_max_c"] >= t.heat_mod_c).sum())
        crop_note = f" for {crop}" if crop else ""

        if peak >= t.heat_high_c or hot_days >= 4:
            level = "high"
            summary = f"Peak temperature of {peak:.1f}°C ({hot_days} hot days) poses heat-stress risk{crop_note} in the {zone} zone."
        elif peak >= t.heat_mod_c:
            level = "moderate"
            summary = f"Elevated daytime temperatures up to {peak:.1f}°C may increase crop evapotranspiration{crop_note}."
        else:
            level = "low"
            summary = f"Forecast maximum temperatures (peak {peak:.1f}°C) stay within normal range for the {zone} zone."

        return {
            "type": "high_temperature",
            "title": "High-Temperature Risk",
            "level": level,
            "summary": summary,
            "evidence": {"peak_max_c": round(peak, 1), "hot_days": hot_days, "threshold_mod_c": t.heat_mod_c},
        }

    def _low_temp_risk(self, df: pd.DataFrame, t: RiskThresholds, zone: str) -> Dict[str, Any]:
        if df.empty or df["temp_min_c"].isna().all():
            return self._insufficient("low_temperature", "Low-Temperature / Frost Risk", "Minimum temperature data is missing.")
        lowest = float(df["temp_min_c"].min())

        if lowest <= t.cold_high_c:
            level = "high"
            summary = f"Minimum temperature forecast down to {lowest:.1f}°C presents potential frost or cold-injury risk."
        elif lowest <= t.cold_mod_c:
            level = "moderate"
            summary = f"Cool overnight lows ({lowest:.1f}°C) may slow seedling germination in the {zone} zone."
        else:
            level = "low"
            summary = f"Overnight minimum temperatures (lowest {lowest:.1f}°C) show low cold-stress risk."

        return {
            "type": "low_temperature",
            "title": "Low-Temperature Risk",
            "level": level,
            "summary": summary,
            "evidence": {"lowest_min_c": round(lowest, 1), "frost_threshold_c": t.cold_high_c},
        }

    def _wind_risk(self, df: pd.DataFrame, t: RiskThresholds) -> Dict[str, Any]:
        if df.empty or df["wind_speed_max_kmh"].isna().all():
            return self._insufficient("wind", "Wind Risk", "Wind speed forecast data is missing.")
        max_wind = float(df["wind_speed_max_kmh"].max())

        if max_wind >= t.wind_high_kmh:
            level = "high"
            summary = f"Strong gusts up to {max_wind:.1f} km/h may cause crop lodging, flower drop, or polytunnel damage."
        elif max_wind >= t.wind_mod_kmh:
            level = "moderate"
            summary = f"Breezy conditions up to {max_wind:.1f} km/h; avoid foliar spraying during peak wind hours."
        else:
            level = "low"
            summary = f"Wind speeds remain mild (peak {max_wind:.1f} km/h)."

        return {
            "type": "wind",
            "title": "Wind Risk",
            "level": level,
            "summary": summary,
            "evidence": {"max_wind_kmh": round(max_wind, 1)},
        }

    @staticmethod
    def _insufficient(risk_type: str, title: str, reason: str) -> Dict[str, Any]:
        return {
            "type": risk_type,
            "title": title,
            "level": "insufficient_data",
            "summary": reason,
            "evidence": {},
        }