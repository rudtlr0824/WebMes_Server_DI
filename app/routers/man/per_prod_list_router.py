from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.per_prod_list_schema import PerProdListResponse
from app.services.man.per_prod_list_service import PerProdListService


router = APIRouter(
    prefix="/man/per/prod",
    tags=["MAN - 실적등록"],
)


@router.get("/list", response_model=PerProdListResponse)
def per_prod_list(
    fm_dt: str = Query(..., description="조회 시작일자 YYYY-MM-DD"),
    to_dt: str = Query(..., description="조회 종료일자 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return PerProdListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        fm_dt=fm_dt,
        to_dt=to_dt,
    )