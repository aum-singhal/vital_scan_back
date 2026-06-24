from supabase import create_client, Client
from core.config import settings
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from core.security import security

def get_supabase(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Client:
    # Use anon key, then set the user's JWT to respect RLS
    client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
    if credentials:
        client.postgrest.auth(credentials.credentials)
    return client

def get_service_supabase() -> Client:
    # Bypass RLS using service_role key for background tasks
    return create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
