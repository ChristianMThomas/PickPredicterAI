import json
import os

import firebase_admin
from firebase_admin import auth as firebase_auth
from firebase_admin import credentials
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

_bearer = HTTPBearer(auto_error=False)

# Dev bypass: set FIREBASE_DISABLED=true to skip Firebase init and return a
# hardcoded test UID. Zero effect when unset (production stays unchanged).
_DISABLED = os.environ.get("FIREBASE_DISABLED", "").lower() in ("1", "true", "yes")

# Initialize Firebase Admin SDK once at import time.
# Expects either:
#   FIREBASE_SERVICE_ACCOUNT_PATH  — path to a service account JSON file (mounted secret)
#   FIREBASE_CREDENTIALS_JSON      — raw service account JSON string
# If neither is set, falls back to Application Default Credentials (useful on GCP/Cloud Run).
if not _DISABLED and not firebase_admin._apps:
    _cred_path = os.environ.get("FIREBASE_SERVICE_ACCOUNT_PATH")
    _cred_json = os.environ.get("FIREBASE_CREDENTIALS_JSON")

    if _cred_path:
        cred = credentials.Certificate(_cred_path)
    elif _cred_json:
        cred = credentials.Certificate(json.loads(_cred_json))
    else:
        cred = credentials.ApplicationDefault()

    firebase_admin.initialize_app(cred)


def get_current_user_id(
    creds: HTTPAuthorizationCredentials = Depends(_bearer),
) -> str:
    """
    Verify a Firebase ID token sent as Bearer and return the Firebase UID.
    When FIREBASE_DISABLED=true, skips verification and returns a dev UID.
    """
    if _DISABLED:
        return "dev-user-001"
    if creds is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization header",
        )
    try:
        decoded = firebase_auth.verify_id_token(creds.credentials)
        return decoded["uid"]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid or expired token: {exc}",
        ) from exc
