# config.py
import os
from dotenv import load_dotenv

load_dotenv()

APP_ENV = os.getenv("APP_ENV", "dev").lower()
IS_PROD = APP_ENV == "prod"

# ─────────────────────────────
# CORS 설정
# ─────────────────────────────

_env_origins = os.getenv("CORS_ORIGINS")

if _env_origins:
    CORS_ORIGINS = [o.strip() for o in _env_origins.split(",") if o.strip()]
else:
    if IS_PROD:
        CORS_ORIGINS = [
            "https://www.mycoffeeai.com",
            "https://mycoffeeai.com",
            "https://dev.mycoffeeai.com",
            "https://api.mycoffeeai.com",
            "http://localhost:3000",
            "http://localhost:7110",
            "http://210.217.42.139:8887",
        ]
    else:
        # 개발 환경 CORS 허용
        CORS_ORIGINS = [
            "http://localhost:7000",
            "http://localhost:3000",
            "http://127.0.0.1:8000"
        
        ]

print("APP_ENV =", APP_ENV)
print("FINAL CORS_ORIGINS =", CORS_ORIGINS)

# 쿠키 관련 설정(기존 그대로)
COOKIE_SAMESITE = "none" if IS_PROD else "lax"
COOKIE_SECURE   = True    if IS_PROD else False
COOKIE_DOMAIN   = os.getenv("COOKIE_DOMAIN", ".mycoffeeai.com" if IS_PROD else None)
COOKIE_NAME     = os.getenv("COOKIE_NAME", "access_token")
COOKIE_PATH     = "/"
SESSION_SECONDS = int(os.getenv("SESSION_SECONDS", "3600"))

JWT_SECRET = os.getenv("JWT_SECRET", "CHANGE_ME_TO_A_LONG_RANDOM_SECRET")
JWT_ALG = "HS256"
JWT_MAX_DAYS = int(os.getenv("JWT_MAX_DAYS", "7"))

# --- JWT / Token TTL ---
JWT_ACCESS_SECRET = os.getenv("JWT_ACCESS_SECRET", os.getenv("JWT_SECRET", "CHANGE_ME"))
JWT_REFRESH_SECRET = os.getenv("JWT_REFRESH_SECRET", os.getenv("JWT_SECRET", "CHANGE_ME"))
ACCESS_TTL_SECONDS = int(os.getenv("ACCESS_TTL_SECONDS", "900"))          # 15m
REFRESH_TTL_SECONDS = int(os.getenv("REFRESH_TTL_SECONDS", "2592000"))    # 30d

# --- Cookie names/paths ---
COOKIE_AT_NAME = os.getenv("COOKIE_AT_NAME", "at")   # (선택) 액세스 토큰 쿠키명 - 보통은 헤더로만 씀
COOKIE_RT_NAME = os.getenv("COOKIE_RT_NAME", "rt")   # 리프레시 토큰 쿠키명
COOKIE_RT_PATH = os.getenv("COOKIE_RT_PATH", "/auth/refresh")  # 리프레시 스코프 최소화




