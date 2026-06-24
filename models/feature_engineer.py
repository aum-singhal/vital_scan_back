import pandas as pd
import numpy as np

def engineer_features(df: pd.DataFrame, metadata: dict) -> pd.DataFrame:
    """
    Engineers features for the XGBoost risk model.
    Input: Normalized DataFrame and original scale metadata
    Output: DataFrame with 1 row of extracted features
    """
    if df.empty:
        # Default empty features
        return pd.DataFrame([{
            "hr_mean_7d": 0.0, "hr_std_7d": 0.0, "spo2_mean_7d": 0.0,
            "sleep_avg_7d": 0.0, "steps_avg_7d": 0.0, "activity_trend": 0.0,
            "hr_spike": 0, "spo2_drop": 0, "sleep_deficit": 0
        }])
        
    df_sorted = df.sort_values("timestamp")
    
    # Use normalized data for the rolling features as XGBoost can handle them
    hr_mean_7d = df_sorted["hr"].mean()
    hr_std_7d = df_sorted["hr"].std() if len(df_sorted) > 1 else 0.0
    spo2_mean_7d = df_sorted["spo2"].mean()
    sleep_avg_7d = df_sorted["sleep_score"].mean()
    steps_avg_7d = df_sorted["steps"].mean()
    
    if len(df_sorted) > 1:
        x = np.arange(len(df_sorted))
        y = df_sorted["steps"].values
        slope, _ = np.polyfit(x, y, 1)
    else:
        slope = 0.0
        
    activity_trend = slope
    
    # Calculate anomaly flags using un-normalized (raw) data
    raw_hr = df_sorted["hr"] * (metadata["hr"]["max"] - metadata["hr"]["min"]) + metadata["hr"]["min"]
    raw_spo2 = df_sorted["spo2"] * (metadata["spo2"]["max"] - metadata["spo2"]["min"]) + metadata["spo2"]["min"]
    raw_sleep = df_sorted["sleep_score"] * (metadata["sleep_score"]["max"] - metadata["sleep_score"]["min"]) + metadata["sleep_score"]["min"]
    
    hr_spike = int((raw_hr > 100).any())
    spo2_drop = int((raw_spo2 < 94).any())
    sleep_deficit = int((raw_sleep < 6).any())
    
    features = {
        "hr_mean_7d": hr_mean_7d,
        "hr_std_7d": hr_std_7d,
        "spo2_mean_7d": spo2_mean_7d,
        "sleep_avg_7d": sleep_avg_7d,
        "steps_avg_7d": steps_avg_7d,
        "activity_trend": activity_trend,
        "hr_spike": hr_spike,
        "spo2_drop": spo2_drop,
        "sleep_deficit": sleep_deficit
    }
    
    return pd.DataFrame([features])
