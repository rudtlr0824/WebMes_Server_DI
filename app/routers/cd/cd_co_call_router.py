from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.cd.cd_co_call_schema import CdCoCallResponse
from app.services.cd.cd_co_call_service import CdCoCallService

router = APIRouter(
    prefix="/cd/co-call",
    tags=["Code - 콤보조회"]
)


@router.get(
    "",
    response_model=CdCoCallResponse,
    summary="Get Company Combo List"
)
def get_cd_co_call(
    coTpCd: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = current_user.get("chnlCd")
    if not chnl_cd:
        raise HTTPException(status_code=401, detail="chnlCd 정보가 없습니다.")

    # 프론트에서 null / NULL / "" 문자열로 보내는 경우 보정
    if coTpCd in ("null", "NULL", ""):
        coTpCd = None

    return CdCoCallService.get_cd_co_call(
        db=db,
        chnl_cd=chnl_cd,
        co_tp_cd=coTpCd,
    )