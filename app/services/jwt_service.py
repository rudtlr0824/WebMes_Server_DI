from datetime import datetime, timedelta, timezone
from jose import jwt
import uuid

from config import (
    JWT_ALG,
    JWT_ACCESS_SECRET, JWT_REFRESH_SECRET,
    ACCESS_TTL_SECONDS, REFRESH_TTL_SECONDS,
    IS_PROD
)

ISSUER = "mycoffeeai"

def _now_ts():
    return int(datetime.now(timezone.utc).timestamp())

def issue_access_token(user_id: str) -> tuple[str, int]:
    iat = _now_ts()
    exp = iat + ACCESS_TTL_SECONDS
    token = jwt.encode({
        "sub": user_id,
        "type": "access",
        "iss": ISSUER,
        "iat": iat,
        "exp": exp,
        "jti": str(uuid.uuid4()),
    }, JWT_ACCESS_SECRET, algorithm=JWT_ALG)
    return token, ACCESS_TTL_SECONDS

def issue_refresh_token(user_id: str) -> str:
    iat = _now_ts()
    exp = iat + REFRESH_TTL_SECONDS
    return jwt.encode({
        "sub": user_id,
        "type": "refresh",
        "iss": ISSUER,
        "iat": iat,
        "exp": exp,
        "jti": str(uuid.uuid4()),
    }, JWT_REFRESH_SECRET, algorithm=JWT_ALG)

def verify_refresh(rt: str) -> dict:
    """
    - 서명/exp/iss 검사
    - type=refresh 확인
    """
    payload = jwt.decode(rt, JWT_REFRESH_SECRET, algorithms=[JWT_ALG], issuer=ISSUER)
    if payload.get("type") != "refresh":
        raise ValueError("RT_INVALID_TYPE")
    if not payload.get("sub") or not payload.get("jti"):
        raise ValueError("RT_INVALID")
    return payload
