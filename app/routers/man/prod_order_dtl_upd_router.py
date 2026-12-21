from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_order_dtl_upd_schema import (
    ProdOrderDtlUpdRequest,
    ProdOrderDtlUpdResponse,
)
from app.services.man.prod_order_dtl_upd_service import ProdOrderDtlUpdService


router = APIRouter(
    prefix="/man/prod/order/dtl",
    tags=["MAN - 주문생산작업지시등록"],
)


@router.put(
    "/update",
    response_model=ProdOrderDtlUpdResponse,
    summary="주문생산 작업지시 수정",
)
def prod_order_dtl_update(
    payload: ProdOrderDtlUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdOrderDtlUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
