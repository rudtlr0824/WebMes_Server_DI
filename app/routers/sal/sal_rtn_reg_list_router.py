from datetime import date
from typing import Literal
from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.sal_rtn_reg_list_schema import SalRtnRegListItem
from app.services.sal.sal_rtn_reg_list_service import SalRtnRegListService

router = APIRouter(prefix="/sal/return", tags=["SAL - 반품등록"])


@router.get('/reg/list', response_model=list[SalRtnRegListItem], summary="반품등록 내역 조회", description="선택한 원출고번호 + 원출고순번에 연결된 반품품목을 조회합니다. 두 조건은 함께 필수입니다. 날짜·상태를 생략하면 반품일자와 관계없이 R/A/C 전체를 반환합니다. 승인대기 R만 수정·취소 가능합니다.")
def reg_list(
    org_insrl_no: str = Query(..., alias="orgInsrlNo", min_length=1, max_length=15, pattern=r".*\S.*", description="선택한 상단 원출고번호. orgInsrlSeq와 함께 필수", examples=["O261020-0001"]),
    org_insrl_seq: int = Query(..., alias="orgInsrlSeq", gt=0, le=99999, description="선택한 상단 원출고순번. orgInsrlNo와 함께 필수", examples=[1]),
    fm_dt: date | None = Query(None, alias="fmDt", description="조회 시작일", examples=["2026-10-21"]),
    to_dt: date | None = Query(None, alias="toDt", description="조회 종료일", examples=["2026-10-21"]),
    co_no: str | None = Query(None, alias="coNo", max_length=50, description="거래처코드", examples=[None]),
    area_cd: str | None = Query(None, alias="areaCd", max_length=20, description="영업지역코드", examples=[None]),
    rtn_st: Literal["R", "A", "C"] | None = Query(None, alias="rtnSt", description="상세: R 승인대기, A 승인완료, C 신청취소. 생략 전체"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if not current_user.get("chnlCd"):
        raise HTTPException(status_code=401, detail="로그인 채널코드와 사용자 ID를 확인할 수 없습니다.")
    if (fm_dt and to_dt and fm_dt > to_dt) or to_dt == date.max:
        raise HTTPException(status_code=422, detail="조회 일자 범위를 확인하세요.")
    return SalRtnRegListService.get_list(db=db, chnl_cd=current_user["chnlCd"], org_insrl_no=org_insrl_no, org_insrl_seq=org_insrl_seq, fm_dt=fm_dt.isoformat() if fm_dt else None, to_dt=to_dt.isoformat() if to_dt else None, co_no=co_no, area_cd=area_cd, rtn_st=rtn_st)
