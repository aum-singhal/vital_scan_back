from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

class RecommendationCard(BaseModel):
    type: str = Field(..., description='e.g. "diet", "exercise", "lifestyle"')
    title: str
    detail: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    reasoning: str
    disclaimer: str = Field(default="This is not medical advice. Consult a doctor.")

class RecommendationResponse(BaseModel):
    recommendations: List[RecommendationCard]
    generated_at: str
    user_id: str

class AnalyseRequest(BaseModel):
    user_id: str
