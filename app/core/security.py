import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import jwt, JWTError

from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.environ["JWT_ACCESS_SECRET"]
REFRESH_KEY = os.environ["JWT_REFRESH_SECRET"]
if not SECRET_KEY.strip() or not REFRESH_KEY.strip():
    raise RuntimeError("Missing JWT signing key")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60        # 1시간
REFRESH_TOKEN_EXPIRE_DAYS = 14          # 14일


# =====================================================
# ACCESS TOKEN
# =====================================================
def create_access_token(
    *,
    subject: str,
    chnl_cd: str,
    claims: dict | None = None,
) -> str:
    payload = {
        "sub": subject,
        "chnlCd": chnl_cd,
        "type": "access",
        "exp": datetime.now(timezone.utc)
        + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    if claims:
        payload.update(claims)

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            return None
        return payload
    except JWTError:
        return None


# =====================================================
# REFRESH TOKEN
# =====================================================
def create_refresh_token(
    *,
    subject: str,
    chnl_cd: str,
    claims: dict | None = None,
) -> tuple[str, datetime]:
    expires_at = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    payload = {
        "sub": subject,
        "chnlCd": chnl_cd,
        "type": "refresh",
        "exp": expires_at,
    }

    if claims:
        payload.update(claims)

    token = jwt.encode(payload, REFRESH_KEY, algorithm=ALGORITHM)
    return token, expires_at


def decode_refresh_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, REFRESH_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            return None
        return payload
    except JWTError:
        return None
