from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_order_mst_list_schema import ProdOrderMstListResponse
from app.services.man.prod_order_mst_list_service import ProdOrderMstListService


router = APIRouter(
    prefix="/man/prod/order/mst",
    tags=["MAN - 주문생산작업지시등록"],
)


@router.get("/list", response_model=ProdOrderMstListResponse)
def prod_order_mst_list(
    fm_dt: str = Query(..., description="조회 시작일자 YYYY-MM-DD"),
    to_dt: str = Query(..., description="조회 종료일자 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdOrderMstListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        fm_dt=fm_dt,
        to_dt=to_dt,
    )