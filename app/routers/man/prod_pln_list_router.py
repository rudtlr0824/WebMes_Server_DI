from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_pln_list_schema import ProdPlnListResponse
from app.services.man.prod_pln_list_service import ProdPlnListService


router = APIRouter(
    prefix="/man/prod/pln",
    tags=["MAN - 계획작업지시등록"],
)


@router.get("/list", response_model=ProdPlnListResponse)
def prod_pln_list(
    fm_dt: str = Query(..., description="조회 시작일자 YYYY-MM-DD"),
    to_dt: str = Query(..., description="조회 종료일자 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdPlnListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        fm_dt=fm_dt,
        to_dt=to_dt,
    )