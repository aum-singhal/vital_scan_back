import pandas as pd
from datetime import datetime

LOINC_MAP = {
    "8867-4": "hr",
    "2708-6": "spo2",
    "55423-8": "steps",
    "93832-4": "sleep_score",
    "41982-0": "body_fat_pct",
    "41981-2": "calories"
}

def preprocess_vitals(fhir_observations: list) -> tuple[pd.DataFrame, dict]:
    """
    Parses a list of FHIR R4 Observations into a normalized pandas DataFrame.
    Returns:
        normalized_df: DataFrame with 0-1 scaled values
        metadata: Dictionary with min/max for inverse transform
    """
    data = []
    
    for obs in fhir_observations:
        if obs.get("resourceType") != "Observation":
            continue
        
        try:
            timestamp_str = obs.get("effectiveDateTime")
            if not timestamp_str:
                continue
            timestamp = pd.to_datetime(timestamp_str)
            
            coding = obs.get("code", {}).get("coding", [])
            loinc_code = None
            for c in coding:
                if c.get("system") == "http://loinc.org":
                    loinc_code = c.get("code")
                    break
            
            if not loinc_code or loinc_code not in LOINC_MAP:
                continue
                
            col_name = LOINC_MAP[loinc_code]
            value = obs.get("valueQuantity", {}).get("value")
            
            if value is not None:
                data.append({
                    "timestamp": timestamp,
                    "metric": col_name,
                    "value": float(value)
                })
        except Exception:
            continue
            
    df = pd.DataFrame(data)
    expected_cols = ["timestamp", "hr", "spo2", "steps", "sleep_score", "body_fat_pct", "muscle_mass_kg", "calories"]
    
    if df.empty:
        empty_df = pd.DataFrame(columns=expected_cols)
        empty_metadata = {c: {"min": 0.0, "max": 1.0} for c in expected_cols if c != "timestamp"}
        return empty_df, empty_metadata
        
    df_pivot = df.pivot_table(index="timestamp", columns="metric", values="value").reset_index()
    
    for col in expected_cols:
        if col not in df_pivot.columns:
            df_pivot[col] = float('nan')
            
    df_pivot = df_pivot[expected_cols].sort_values(by="timestamp")
    
    # Handle missing values
    # forward-fill for HR/SpO2
    df_pivot["hr"] = df_pivot["hr"].ffill().bfill().fillna(70.0)
    df_pivot["spo2"] = df_pivot["spo2"].ffill().bfill().fillna(98.0)
    
    # zero-fill for steps/calories
    df_pivot["steps"] = df_pivot["steps"].fillna(0.0)
    df_pivot["calories"] = df_pivot["calories"].fillna(0.0)
    
    # Others
    df_pivot["sleep_score"] = df_pivot["sleep_score"].ffill().bfill().fillna(0.0)
    df_pivot["body_fat_pct"] = df_pivot["body_fat_pct"].ffill().bfill().fillna(0.0)
    df_pivot["muscle_mass_kg"] = df_pivot["muscle_mass_kg"].ffill().bfill().fillna(0.0)
    
    # Normalise all values to 0-1 scale
    metadata = {}
    normalized_df = df_pivot.copy()
    
    for col in expected_cols:
        if col == "timestamp":
            continue
        c_min = df_pivot[col].min()
        c_max = df_pivot[col].max()
        if pd.isna(c_min) or pd.isna(c_max) or c_min == c_max:
            normalized_df[col] = 0.0
            metadata[col] = {"min": 0.0, "max": 1.0}
        else:
            normalized_df[col] = (df_pivot[col] - c_min) / (c_max - c_min)
            metadata[col] = {"min": float(c_min), "max": float(c_max)}
            
    return normalized_df, metadata
