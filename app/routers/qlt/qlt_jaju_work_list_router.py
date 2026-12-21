from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.qlt.qlt_jaju_work_list_schema import QltJajuWorkListResponse
from app.services.qlt.qlt_jaju_work_list_service import QltJajuWorkListService


router = APIRouter(
    prefix="/qlt/jaju",
    tags=["QLT - 자주검사"],
)


@router.get(
    "/work/list",
    response_model=QltJajuWorkListResponse,
    summary="자주검사 재공품 목록 조회",
    description="작업시작일자 기준 생산실적 조회. 바코드는 작업지시번호 포함 검색입니다.",
)
def get_qlt_jaju_work_list(
    fmDt: date = Query(..., description="작업시작일자 시작 (YYYY-MM-DD)"),
    toDt: date = Query(..., description="작업시작일자 종료 (YYYY-MM-DD)"),
    barcdVal: Optional[str] = Query(None, max_length=50, description="작업지시번호 포함 검색"),
    routCd: Optional[str] = Query(None, max_length=50, description="공정코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = current_user.get("chnlCd")
    if not chnl_cd:
        raise HTTPException(status_code=401, detail="토큰에서 CHNL_CD를 찾을 수 없습니다.")
    if fmDt > toDt or toDt == date.max:
        raise HTTPException(status_code=422, detail="조회 일자 범위를 확인하세요.")

    return QltJajuWorkListService.get_qlt_jaju_work_list(
        db=db,
        chnl_cd=chnl_cd,
        fm_dt=fmDt,
        to_dt=toDt,
        barcd_val=barcdVal,
        rout_cd=routCd,
    )
