from fastapi import APIRouter, Depends, HTTPException
from typing import List
from core.security import get_current_user
from core.database import get_supabase
from schemas.vitals import Observation
from jobs.tasks import run_ai_analysis
from supabase import Client

router = APIRouter(prefix="/health/vitals", tags=["vitals"])

@router.post("")
async def create_vitals(
    observations: List[Observation],
    user_id: str = Depends(get_current_user),
    db: Client = Depends(get_supabase)
):
    records = []
    for obs in observations:
        records.append({
            "user_id": user_id,
            "timestamp": obs.effectiveDateTime.isoformat(),
            "data_source": obs.device.display if obs.device else "Unknown",
            "fhir_observation": obs.model_dump(mode='json')
        })
    
    # Store to TimescaleDB via Supabase
    response = db.table("vitals").insert(records).execute()
    
    # Trigger analysis synchronously
    run_ai_analysis(user_id)
    
    return {"status": "success", "stored_count": len(records)}

@router.get("/history")
async def get_vitals_history(
    start_time: str,
    end_time: str,
    vital_type: str = None,
    bucket_size: str = "1d",
    user_id: str = Depends(get_current_user),
    db: Client = Depends(get_supabase)
):
    # Call RPC function for TimescaleDB aggregation
    response = db.rpc("get_vitals_history", {
        "p_user_id": user_id,
        "p_start_time": start_time,
        "p_end_time": end_time,
        "p_vital_type": vital_type,
        "p_bucket_size": bucket_size
    }).execute()
    
    return {"data": response.data}
