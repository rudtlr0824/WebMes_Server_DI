from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_clz_close_cancel_schema import PurClzCloseCancelReq, PurClzCloseCancelRes
from app.services.pur.pur_clz_close_cancel_service import PurClzCloseCancelService

router = APIRouter(
    prefix="/pur/cal/clz",
    tags=["PUR - 매입정산마감"],
)


@router.delete("/cancel", response_model=PurClzCloseCancelRes)
def cancel_pur_clz_close(
    pur_clz_yrmon: str = Query(..., pattern=r"^\d{6}$", description="정산년월(YYYYMM)"),
    co_no: str = Query(..., description="거래처번호(매입처코드)"),
    area_cd: str = Query(..., description="지역코드"),
    itm_cd: str = Query(..., description="품목코드"),
    sl_adj_cd: str = Query(..., description="정산조정코드"),
    inaud_dt: date = Query(..., description="입출고검수일자"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurClzCloseCancelRes:
    req = PurClzCloseCancelReq(
        pur_clz_yrmon=pur_clz_yrmon,
        co_no=co_no,
        area_cd=area_cd,
        itm_cd=itm_cd,
        sl_adj_cd=sl_adj_cd,
        inaud_dt=inaud_dt,
    )

    return PurClzCloseCancelService.cancel(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
    )
