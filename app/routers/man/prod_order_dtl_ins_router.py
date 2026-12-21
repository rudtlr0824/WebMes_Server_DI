from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_order_dtl_ins_schema import (
    ProdOrderDtlInsRequest,
    ProdOrderDtlInsResponse,
)
from app.services.man.prod_order_dtl_ins_service import ProdOrderDtlInsService


router = APIRouter(
    prefix="/man/prod/order/dtl",
    tags=["MAN - 주문생산작업지시등록"],
)


@router.post("/create", response_model=ProdOrderDtlInsResponse)
def prod_order_dtl_create(
    payload: ProdOrderDtlInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdOrderDtlInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )