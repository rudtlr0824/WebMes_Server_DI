from fastapi import APIRouter, Depends, Header, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth.auth_schema import (
    LoginRequest, LoginResponse,
    RefreshRequest, RefreshResponse,
    LogoutRequest, CommonResponse
)
from app.services.auth.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["로그인"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    rtn_cd, rtn_msg, user, access_token, refresh_token = AuthService.login(
        db=db,
        chnl_cd=payload.chnlCd,
        usr_id=payload.usrId,
        usr_pwd=payload.usrPwd,
    )
    return LoginResponse(
        rtnCd=rtn_cd,
        rtnMsg=rtn_msg,
        user=user,
        accessToken=access_token,
        refreshToken=refresh_token,
    )


@router.post("/refresh", response_model=RefreshResponse)
def refresh(
    payload: RefreshRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    rtn_cd, rtn_msg, access_token, new_refresh = AuthService.refresh(
        db=db,
        refresh_token=payload.refreshToken,
    )
    if rtn_cd != "OK":
        response.status_code = status.HTTP_401_UNAUTHORIZED

    return RefreshResponse(
        rtnCd=rtn_cd,
        rtnMsg=rtn_msg,
        accessToken=access_token,
        refreshToken=new_refresh,
    )


@router.post("/logout", response_model=CommonResponse)
def logout(payload: LogoutRequest, db: Session = Depends(get_db)):
    rtn_cd, rtn_msg = AuthService.logout(db=db, refresh_token=payload.refreshToken)
    return CommonResponse(rtnCd=rtn_cd, rtnMsg=rtn_msg)


@router.post("/logout-all", response_model=CommonResponse)
def logout_all(
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
):
    if not authorization or not authorization.lower().startswith("bearer "):
        return CommonResponse(
            rtnCd="INVALID_ACCESS",
            rtnMsg="Authorization 헤더가 필요합니다. (Bearer <token>)"
        )

    access_token = authorization.split(" ", 1)[1].strip()
    rtn_cd, rtn_msg = AuthService.logout_all_by_access(db=db, access_token=access_token)
    return CommonResponse(rtnCd=rtn_cd, rtnMsg=rtn_msg)
