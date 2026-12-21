from datetime import date
from typing import Literal
from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.sal_rtn_mst_list_schema import SalRtnMstListItem
from app.services.sal.sal_rtn_mst_list_service import SalRtnMstListService

router = APIRouter(prefix="/sal/return", tags=["SAL - 반품등록"])


@router.get('/master/list', response_model=list[SalRtnMstListItem], summary="반품 마스터 조회", description="반품 마스터 조회. 마스터 조회조건 A는 전체, Y는 승인완료. 상세 상태 A는 승인완료입니다.")
def mst_list(
    fm_dt: date = Query(..., alias="fmDt", description="조회 시작일", examples=["2026-10-21"]),
    to_dt: date = Query(..., alias="toDt", description="조회 종료일", examples=["2026-10-21"]),
    co_no: str | None = Query(None, alias="coNo", max_length=50, description="거래처코드", examples=[None]),
    area_cd: str | None = Query(None, alias="areaCd", max_length=20, description="영업지역코드", examples=[None]),
    rtn_no: str | None = Query(None, alias="rtnNo", max_length=20, description="반품번호 부분검색", examples=[None]),
    rtn_st: Literal["A", "R", "P", "Y", "C"] = Query('A', alias="rtnSt", description="마스터: A 전체, R 대기, P 혼재, Y 승인완료, C 취소"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    if (fm_dt and to_dt and fm_dt > to_dt) or to_dt == date.max:
        raise HTTPException(status_code=422, detail="조회 일자 범위를 확인하세요.")
    return SalRtnMstListService.get_list(db=db, chnl_cd=current_user["chnlCd"], fm_dt=fm_dt.isoformat() if fm_dt else None, to_dt=to_dt.isoformat() if to_dt else None, co_no=co_no, area_cd=area_cd, rtn_no=rtn_no, rtn_st=rtn_st)
