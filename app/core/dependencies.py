from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.services.auth.login_session_service import (
    LoginSessionService,
    LoginSessionStatus,
)

# Swagger / FastAPI 공통 Bearer 스키마
bearer_scheme = HTTPBearer(auto_error=True)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """
    Authorization: Bearer <accessToken>
    """

    token = credentials.credentials

    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 토큰입니다.",
        )

    # payload 예시
    # {
    #   "sub": "JSS",
    #   "chnlCd": "C250515-JY",
    #   "type": "access",
    #   "grpId": "",
    #   "grpNm": "",
    #   "usrN1stNm": "시스템관리자",
    #   "exp": 1768200220
    # }

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access Token이 아닙니다.",
        )

    session_status = LoginSessionService.get_status(db=db, payload=payload)
    if session_status != LoginSessionStatus.ACTIVE:
        if session_status == LoginSessionStatus.REPLACED:
            error_code = "SESSION_REPLACED"
            error_message = "다른 곳에서 로그인되어 로그아웃되었습니다."
        else:
            error_code = "SESSION_INVALID"
            error_message = "로그인 세션이 종료되었거나 유효하지 않습니다."

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "rtnCd": error_code,
                "rtnMsg": error_message,
            },
        )

    return {
        "usrId": payload.get("usrId") or payload.get("sub"),
        "chnlCd": payload.get("chnlCd"),
        "grpId": payload.get("grpId"),
    }
