import os
import datetime
from typing import Optional, Dict, Any

import jwt
from django.contrib.auth.hashers import make_password, check_password
from django.http import HttpRequest
from pymongo import MongoClient


MONGO_URI = os.environ.get("MONGODB_URI", "mongodb://127.0.0.1:27017")
MONGO_DB_NAME = os.environ.get("MONGODB_DB", "forensics_cryptic")
JWT_SECRET = os.environ.get("JWT_SECRET", os.environ.get("SECRET_KEY", "dev-secret-change-me"))
JWT_ALG = "HS256"
JWT_EXP_MIN = int(os.environ.get("JWT_EXP_MINUTES", "60"))
JWT_COOKIE_NAME = os.environ.get("JWT_COOKIE_NAME", "access_token")

_client: Optional[MongoClient] = None


def get_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URI)
    return _client


def users_col():
    db = get_client()[MONGO_DB_NAME]
    return db["users"]


def _serialize_user(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Return a JSON-serializable user dict (no password, ObjectId/datetime converted)."""
    if not doc:
        return doc
    d = dict(doc)
    # Remove sensitive
    d.pop("password", None)
    # Convert _id and dates
    if "_id" in d:
        try:
            d["id"] = str(d.pop("_id"))
        except Exception:
            d["id"] = d.pop("_id")
    for key in ("created_at", "updated_at", "last_login"):
        if key in d and isinstance(d[key], (datetime.datetime,)):
            try:
                d[key] = d[key].isoformat()
            except Exception:
                pass
    return d


def create_user(email: str, password: str, name: Optional[str] = None) -> Dict[str, Any]:
    email = email.strip().lower()
    if users_col().find_one({"email": email}):
        raise ValueError("Email already registered")
    hashed = make_password(password)
    doc = {
        "email": email,
        "password": hashed,
        "name": name or email.split("@")[0],
        "created_at": datetime.datetime.utcnow(),
    }
    users_col().insert_one(doc)
    return _serialize_user(doc)


def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    email = email.strip().lower()
    doc = users_col().find_one({"email": email})
    if not doc:
        return None
    if not check_password(password, doc.get("password", "")):
        return None
    return _serialize_user(doc)


def make_jwt(payload: Dict[str, Any]) -> str:
    now = datetime.datetime.utcnow()
    to_encode = {
        **payload,
        "iat": now,
        "exp": now + datetime.timedelta(minutes=JWT_EXP_MIN),
    }
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALG)


def parse_jwt(token: str) -> Optional[Dict[str, Any]]:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except Exception:
        return None


def get_user_from_request(request: HttpRequest) -> Optional[Dict[str, Any]]:
    token = request.COOKIES.get(JWT_COOKIE_NAME)
    if not token:
        # Also allow Authorization: Bearer <token>
        auth = request.META.get("HTTP_AUTHORIZATION", "")
        if auth.lower().startswith("bearer "):
            token = auth.split(" ", 1)[1].strip()
    if not token:
        return None
    data = parse_jwt(token)
    if not data:
        return None
    email = data.get("sub")
    if not email:
        return None
    user = users_col().find_one({"email": email})
    if not user:
        return None
    return _serialize_user(user)
