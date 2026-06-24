import os
import json
import google.generativeai as genai
import pydantic

genai.configure(api_key=os.environ.get("GEMINI_API_KEY", "dummy_key"))
model = genai.GenerativeModel('gemini-2.0-flash')

class RecommendationCard(pydantic.BaseModel):
    type: str
    title: str
    detail: str
    confidence_score: float
    reasoning: str
    disclaimer: str

def generate_recommendations(risk: dict, pattern: dict, profile: dict) -> list[dict]:
    sys_prompt = (
        "You are a wellness advisor. You follow ICMR dietary guidelines for Indian adults. "
        "You never diagnose diseases. You always recommend the user consult a doctor for medical concerns. "
        "All advice is general wellness guidance only."
    )
    
    prompt = (
        f"User Profile: {json.dumps(profile)}\n"
        f"Risk Analysis: {json.dumps(risk)}\n"
        f"Behaviour Pattern: {json.dumps(pattern)}\n\n"
        "Generate a list of 3-5 personalised wellness recommendations. "
        "Types must be one of: diet, exercise, lifestyle, alert. "
        "For the disclaimer field, you must exactly output: 'This is not medical advice. Consult a doctor.' "
        "Confidence score should be a float between 0.0 and 1.0."
    )
    
    try:
        response = model.generate_content(
            contents=[
                {"role": "user", "parts": [sys_prompt + "\n\n" + prompt]}
            ],
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=list[RecommendationCard]
            )
        )
        
        cards = json.loads(response.text)
        
        # Enforce exact disclaimer
        for card in cards:
            card["disclaimer"] = "This is not medical advice. Consult a doctor."
            
        return cards
    except Exception:
        # Fallback card on failure
        return [{
            "type": "alert",
            "title": "Recommendations Unavailable",
            "detail": "Our AI engine is currently unavailable. Please check back later.",
            "confidence_score": 0.0,
            "reasoning": "System error or API timeout.",
            "disclaimer": "This is not medical advice. Consult a doctor."
        }]
