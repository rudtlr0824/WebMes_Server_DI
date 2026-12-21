from __future__ import annotations

from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.pur.pur_ord_mst_list_service import PurOrdMstService
from app.schemas.pur.pur_ord_mst_list_schema import PurOrdMstListRes
from app.schemas.pur.pur_ord_mst_list_schema import PurOrdMstListReq

router = APIRouter(
    prefix="/pur/ord/mst",
    tags=["PUR - 발주서등록"],
)


@router.get("/list", response_model=PurOrdMstListRes)
def pur_ord_mst_list(
    fm_dt: date = Query(...),
    to_dt: date = Query(...),
    area_cd: str = Query(..., max_length=10),
    co_cd: str | None = Query(None, max_length=20),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdMstListRes:
    # ✅ GET에서는 payload가 없으니 req를 만들어서 서비스에 넘김
    req = PurOrdMstListReq(fm_dt=fm_dt, to_dt=to_dt, area_cd=area_cd, co_cd=co_cd)

    items = PurOrdMstService.get_list(
        db=db,
        req=req,
        chnl_cd=current_user["chnlCd"],
    )
    return PurOrdMstListRes(items=items)
