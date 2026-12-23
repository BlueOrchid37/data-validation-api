# Login with JWT. A JWT is a signed "entry pass" that expires.
import os
import secrets
import time

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

USERNAME = os.getenv("APP_USERNAME", "admin")
PASSWORD = os.getenv("APP_PASSWORD", "admin123")  # for your computer only
if os.getenv("RENDER") and not os.getenv("APP_PASSWORD"):
    raise RuntimeError("Set APP_PASSWORD in Render's Environment settings")
# A new random key on every restart, unless you set SECRET_KEY
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)


def create_token(username):
    data = {"sub": username, "exp": int(time.time()) + 30 * 60}  # 30 minutes
    return jwt.encode(data, SECRET_KEY, algorithm="HS256")


def require_login(pass_: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    """Put this on any URL that needs login."""
    try:
        return jwt.decode(pass_.credentials, SECRET_KEY, algorithms=["HS256"])["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Please log in again")
