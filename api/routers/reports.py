from fastapi import APIRouter, Depends, HTTPException, Query, Request
from core.security import get_current_user
from core.config import settings
from core.limiter import limiter
from datetime import datetime, timedelta
from jose import jwt, JWTError

router = APIRouter(prefix="/health/report", tags=["reports"])

@router.get("/qr")
async def generate_qr_token(user_id: str = Depends(get_current_user)):
    # Create short-lived JWT (15 min expiry)
    expires_at = datetime.utcnow() + timedelta(minutes=15)
    payload = {
        "sub": user_id,
        "report_id": "latest",
        "exp": expires_at,
        "type": "qr_token"
    }
    
    qr_token = jwt.encode(payload, settings.SUPABASE_JWT_SECRET, algorithm="HS256")
    
    return {
        "qr_token": qr_token,
        "expires_at": expires_at.isoformat() + "Z"
    }

@router.get("/doctor")
@limiter.limit("5/minute")
async def get_doctor_report(request: Request, token: str = Query(...)):
    try:
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False}
        )
        if payload.get("type") != "qr_token":
            raise HTTPException(status_code=401, detail="Invalid token type")
            
        user_id = payload.get("sub")
        # In a real app we'd fetch the report from the DB
        # Stub for Phase 3
        return {
            "patient_name": "Patient Stub",
            "report_date": datetime.utcnow().isoformat() + "Z",
            "pdf_url": f"https://project.supabase.co/storage/v1/object/public/reports/{user_id}.pdf",
            "data_summary": {
                "average_hr": 75
            }
        }
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired QR token")
