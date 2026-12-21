from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.pur.pur_ord_result_list_service import PurOrdResultListService
from app.schemas.pur.pur_ord_result_list_schema import PurOrdResultListReq, PurOrdResultListRes

router = APIRouter(
    prefix="/pur/ord/result",
    tags=["PUR - 발주현황"],
)


@router.get("/list", response_model=PurOrdResultListRes)
def pur_ord_result_list(
    fm_dt: date = Query(...),
    to_dt: date = Query(...),
    area_cd: Optional[str] = Query(None, max_length=10),
    pur_co_cd: Optional[str] = Query(None, max_length=20),
    pur_clz_flg: Optional[str] = Query(None, max_length=1),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdResultListRes:
    req = PurOrdResultListReq(
        fm_dt=fm_dt,
        to_dt=to_dt,
        area_cd=area_cd,
        pur_co_cd=pur_co_cd,
        pur_clz_flg=pur_clz_flg,
    )

    items = PurOrdResultListService.get_list(
        db=db,
        req=req,
        chnl_cd=current_user["chnlCd"],
    )
    return PurOrdResultListRes(items=items)
