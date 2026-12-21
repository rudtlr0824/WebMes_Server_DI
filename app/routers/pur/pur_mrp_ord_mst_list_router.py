from __future__ import annotations

from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.pur.pur_mrp_ord_mst_list_service import PurMrpOrdMstListService
from app.schemas.pur.pur_mrp_ord_mst_list_schema import PurMrpOrdMstListRes
from app.schemas.pur.pur_mrp_ord_mst_list_schema import PurMrpOrdMstListReq

router = APIRouter(
    prefix="/pur/mrp/ord/mst",
    tags=["PUR - MRP발주서등록"],
)


@router.get("/list", response_model=PurMrpOrdMstListRes)
def pur_mrp_ord_mst_list(
    fm_dt: date = Query(...),
    to_dt: date = Query(...),
    area_cd: str = Query(..., max_length=10),
    sl_rlse_no: str | None = Query(None, max_length=20),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurMrpOrdMstListRes:
    # ✅ 빈 문자열은 NULL 로 처리 (미연계 발주 조회)
    req = PurMrpOrdMstListReq(
        fm_dt=fm_dt,
        to_dt=to_dt,
        area_cd=area_cd,
        sl_rlse_no=sl_rlse_no.strip() or None if sl_rlse_no else None,
    )

    items = PurMrpOrdMstListService.get_list(
        db=db,
        req=req,
        chnl_cd=current_user["chnlCd"],
    )
    return PurMrpOrdMstListRes(items=items)
