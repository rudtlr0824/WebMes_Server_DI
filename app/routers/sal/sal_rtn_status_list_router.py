from datetime import date
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.sal_rtn_status_list_schema import SalRtnStatusListItem
from app.services.sal.sal_rtn_status_list_service import SalRtnStatusListService

router = APIRouter(prefix="/sal/return", tags=["SAL - 반품현황"])


@router.get("/status/list", response_model=list[SalRtnStatusListItem], summary="반품현황 조회", description="반품일자 기준 조회 전용. 상태 생략 또는 *는 R/A/C 전체입니다.")
def status_list(
    fm_dt: date = Query(..., alias="fmDt", description="조회 시작일", examples=["2026-10-21"]),
    to_dt: date = Query(..., alias="toDt", description="조회 종료일", examples=["2026-10-21"]),
    co_no: str | None = Query(None, alias="coNo", max_length=50, description="거래처코드", examples=[None]),
    area_cd: str | None = Query(None, alias="areaCd", max_length=20, description="영업지역코드", examples=[None]),
    rtn_st: Literal["R", "A", "C", "*"] | None = Query(None, alias="rtnSt", description="생략 또는 *: 전체 R/A/C, R 승인대기, A 승인완료, C 신청취소"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    if (fm_dt and to_dt and fm_dt > to_dt) or to_dt == date.max:
        raise HTTPException(status_code=422, detail="조회 일자 범위를 확인하세요.")
    return SalRtnStatusListService.get_list(db=db, chnl_cd=current_user["chnlCd"], fm_dt=fm_dt.isoformat() if fm_dt else None, to_dt=to_dt.isoformat() if to_dt else None, co_no=co_no, area_cd=area_cd, rtn_st=rtn_st)
