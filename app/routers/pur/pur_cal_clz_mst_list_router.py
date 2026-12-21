from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_cal_clz_mst_list_schema import PurCalClzMstListReq, PurCalClzMstListRes
from app.services.pur.pur_cal_clz_mst_list_service import PurCalClzMstListService

router = APIRouter(
    prefix="/pur/cal/clz/mst",
    tags=["PUR - 매입정산마감"],
)


@router.get("/list", response_model=PurCalClzMstListRes)
def pur_cal_clz_mst_list(
    fm_dt: str = Query(..., pattern=r"^\d{6}$", description="정산년월(YYYYMM)"),
    co_cd: Optional[str] = Query(None, max_length=20, description="거래처코드(선택)"),
    clz_flg: str = Query(..., pattern=r"^[YN]$", description="마감자료 조회 여부"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurCalClzMstListRes:
    req = PurCalClzMstListReq(
        fm_dt=fm_dt,
        co_cd=co_cd,
        clz_flg=clz_flg,
    )

    items = PurCalClzMstListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
    )
    return PurCalClzMstListRes(items=items)
