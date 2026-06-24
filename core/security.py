from fastapi import Request, HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from core.config import settings
import logging
from supabase import create_client, Client

security = HTTPBearer()

# Create a dedicated client for auth verification
auth_client: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    token = credentials.credentials
    try:
        # Securely verify the token by fetching the user directly from Supabase GoTrue
        user_response = auth_client.auth.get_user(token)
        if user_response and user_response.user:
            return user_response.user.id
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        logging.error(f"Supabase Auth Error: {str(e)}")
        raise HTTPException(status_code=401, detail="Could not validate credentials")
