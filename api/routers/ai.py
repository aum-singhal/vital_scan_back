from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from core.security import get_current_user
from core.database import get_service_supabase
from schemas.ai import RecommendationResponse, AnalyseRequest
from jobs.tasks import run_ai_analysis

router = APIRouter(prefix="/ai", tags=["ai"])

@router.get("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(user_id: str = Depends(get_current_user)):
    db = get_service_supabase()
    
    # Fetch latest recommendations for the user
    response = db.table("recommendations") \
                 .select("created_at, payload") \
                 .eq("user_id", user_id) \
                 .order("created_at", desc=True) \
                 .limit(1) \
                 .execute()
    
    if not response.data:
        raise HTTPException(status_code=404, detail="No recommendations found for this user.")
        
    latest_rec = response.data[0]
    payload = latest_rec["payload"]
    
    # We expect the payload from DB to match the new recommendations array format
    return RecommendationResponse(
        recommendations=payload.get("recommendations", []),
        generated_at=latest_rec["created_at"],
        user_id=user_id
    )

@router.post("/analyse", status_code=202)
async def trigger_analysis(req: AnalyseRequest, user_id: str = Depends(get_current_user)):
    # Verify user is triggering their own analysis, or allow if admin (simplified for now)
    if req.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to trigger analysis for this user.")
        
    # Queue the Celery task
    task = run_ai_analysis.delay(req.user_id)
    
    return {
        "status": "Analysis job queued",
        "job_id": str(task.id)
    }
