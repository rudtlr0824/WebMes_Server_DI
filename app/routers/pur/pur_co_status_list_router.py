from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_co_status_list_schema import PurCoStatusListReq, PurCoStatusListRes
from app.services.pur.pur_co_status_list_service import PurCoStatusListService

router = APIRouter(
    prefix="/pur/co/status",
    tags=["PUR - 거래처별매입현황"],
)


@router.get("/list", response_model=PurCoStatusListRes)
def pur_co_status_list(
    fm_dt: str = Query(..., pattern=r"^\d{6}$", description="조회 시작년월(YYYYMM)"),
    to_dt: str = Query(..., pattern=r"^\d{6}$", description="조회 종료년월(YYYYMM)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurCoStatusListRes:
    req = PurCoStatusListReq(fm_dt=fm_dt, to_dt=to_dt)

    items = PurCoStatusListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
    )
    return PurCoStatusListRes(items=items)
