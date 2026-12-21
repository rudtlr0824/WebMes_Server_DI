from __future__ import annotations

from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_result_list_schema import SlResultListReq, SlResultListRes
from app.services.sal.sl_result_list_service import SlResultListService

router = APIRouter(
    prefix="/sal/sl/result",
    tags=["SAL - 수주현황"],
)

@router.get("/list", response_model=SlResultListRes)
def sl_result_list(
    fm_dt: date = Query(..., description="조회 시작일 (YYYY-MM-DD)"),
    to_dt: date = Query(..., description="조회 종료일 (YYYY-MM-DD)"),
    area_cd: str = Query(..., max_length=10, description="사업장코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> SlResultListRes:
    req = SlResultListReq(fm_dt=fm_dt, to_dt=to_dt, area_cd=area_cd)

    items = SlResultListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
    )
    return SlResultListRes(items=items)