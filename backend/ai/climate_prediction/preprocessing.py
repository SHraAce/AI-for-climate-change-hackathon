from typing import Any, Dict, List, Tuple
import numpy as np
import pandas as pd

REQUIRED_DAILY_COLS = [
    "date", "temp_max_c", "temp_min_c", "precipitation_sum_mm",
    "precipitation_probability_max", "wind_speed_max_kmh",
]

def preprocess_daily_forecast(daily_records: List[Dict[str, Any]]) -> Tuple[pd.DataFrame, List[str]]:
    limitations: List[str] = []
    if not daily_records:
        return pd.DataFrame(columns=REQUIRED_DAILY_COLS), ["No daily forecast records available."]

    df = pd.DataFrame(daily_records)
    for col in REQUIRED_DAILY_COLS:
        if col not in df.columns:
            df[col] = np.nan
            limitations.append(f"Missing column '{col}' in forecast payload.")

    numeric_cols = [c for c in REQUIRED_DAILY_COLS if c != "date"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        missing_count = int(df[col].isna().sum())
        if missing_count > 0:
            limitations.append(f"{missing_count} day(s) missing '{col}' data.")

    return df, limitations

def extract_ml_features(df: pd.DataFrame, agro_zone: str = "unknown") -> Dict[str, Any]:
    """Produces a flat, normalized feature dictionary ready for future Scikit-learn/PyTorch models."""
    if df.empty:
        return {}
    return {
        "agro_zone": agro_zone,
        "mean_temp_max": float(df["temp_max_c"].mean()) if df["temp_max_c"].notna().any() else None,
        "mean_temp_min": float(df["temp_min_c"].mean()) if df["temp_min_c"].notna().any() else None,
        "total_precip_mm": float(df["precipitation_sum_mm"].sum()) if df["precipitation_sum_mm"].notna().any() else None,
        "max_daily_precip_mm": float(df["precipitation_sum_mm"].max()) if df["precipitation_sum_mm"].notna().any() else None,
        "max_wind_kmh": float(df["wind_speed_max_kmh"].max()) if df["wind_speed_max_kmh"].notna().any() else None,
    }