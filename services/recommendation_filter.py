def filter_recommendations(recommendations: list[dict], user_history: list[str]) -> list[dict]:
    """
    Filter recommendations based on:
    - Confidence score >= 0.6
    - Not repeating title from history
    - Max 5 per day
    """
    filtered = []
    
    for rec in recommendations:
        if rec.get("confidence_score", 0.0) < 0.6:
            continue
            
        if rec.get("title") in user_history:
            continue
            
        filtered.append(rec)
        
        if len(filtered) == 5:
            break
            
    return filtered
