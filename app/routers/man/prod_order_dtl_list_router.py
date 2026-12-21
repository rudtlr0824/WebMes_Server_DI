from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_order_dtl_list_schema import ProdOrderDtlListResponse
from app.services.man.prod_order_dtl_list_service import ProdOrderDtlListService


router = APIRouter(
    prefix="/man/prod/order/dtl",
    tags=["MAN - 주문생산작업지시등록"],
)


@router.get("/list", response_model=ProdOrderDtlListResponse)
def prod_order_dtl_list(
    sl_rlse_no: str = Query(..., description="출고번호(SL_RLSE_NO)"),
    sl_rlse_seq: int = Query(..., description="출고순번(SL_RLSE_SEQ)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdOrderDtlListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        sl_rlse_no=sl_rlse_no,
        sl_rlse_seq=sl_rlse_seq,
    )