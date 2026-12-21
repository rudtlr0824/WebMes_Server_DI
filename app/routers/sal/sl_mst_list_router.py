from __future__ import annotations

from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sal.sl_mst_list_service import SlMstListService
from app.schemas.sal.sl_mst_list_schema import SlMstListRes
from app.schemas.sal.sl_mst_list_schema import SlMstListReq

router = APIRouter(
    prefix="/sal/sl/mst",
    tags=["SAL - 수주등록"],
)


@router.get("/list", response_model=SlMstListRes)
def sl_mst_list(
    fm_dt: date = Query(...),
    to_dt: date = Query(...),
    area_cd: str = Query(..., max_length=10),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> SlMstListRes:
    # ✅ GET에서는 payload가 없으니 req를 만들어서 서비스에 넘김
    req = SlMstListReq(fm_dt=fm_dt, to_dt=to_dt, area_cd=area_cd)

    items = SlMstListService.get_list(
        db=db,
        req=req,  # ✅ payload -> req
        chnl_cd=current_user["chnlCd"],
    )
    return SlMstListRes(items=items)