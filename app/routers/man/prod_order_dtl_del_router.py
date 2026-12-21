from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_order_dtl_del_schema import (
    ProdOrderDtlDelRequest,
    ProdOrderDtlDelResponse,
)
from app.services.man.prod_order_dtl_del_service import ProdOrderDtlDelService


router = APIRouter(
    prefix="/man/prod/order/dtl",
    tags=["MAN - 주문생산작업지시등록"],
)


@router.delete(
    "/delete",
    response_model=ProdOrderDtlDelResponse,
    summary="주문생산 작업지시 삭제",
)
def prod_order_dtl_delete(
    payload: ProdOrderDtlDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdOrderDtlDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
