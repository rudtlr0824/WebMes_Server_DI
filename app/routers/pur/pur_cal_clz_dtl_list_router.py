from __future__ import annotations

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_cal_clz_dtl_list_schema import PurCalClzDtlListReq, PurCalClzDtlListRes
from app.services.pur.pur_cal_clz_dtl_list_service import PurCalClzDtlListService

router = APIRouter(
    prefix="/pur/cal/clz/dtl",
    tags=["PUR - 매입정산마감"],
)


@router.get("/{co_no}", response_model=PurCalClzDtlListRes)
def pur_cal_clz_dtl_list(
    co_no: str = Path(..., description="거래처코드"),
    fm_dt: str = Query(..., pattern=r"^\d{6}$", description="정산년월(YYYYMM)"),
    clz_flg: str = Query(..., pattern=r"^[YN]$", description="마감자료 조회 여부"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurCalClzDtlListRes:
    req = PurCalClzDtlListReq(co_cd=co_no, fm_dt=fm_dt, clz_flg=clz_flg)

    items = PurCalClzDtlListService.get_list(db=db, chnl_cd=current_user["chnlCd"], req=req)
    return PurCalClzDtlListRes(items=items)
