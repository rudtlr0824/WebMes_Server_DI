from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.man_prod_call_schema import ManProdCallResponse
from app.services.man.man_prod_call_service import ManProdCallService


router = APIRouter(
    prefix="/man/prod-call",
    tags=["MAN - 조회조건"],
)


@router.get("/list", response_model=ManProdCallResponse)
def man_prod_call(
    fm_dt: str = Query(..., description="조회 시작일자 YYYY-MM-DD"),
    to_dt: str = Query(..., description="조회 종료일자 YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ManProdCallService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        fm_dt=fm_dt,
        to_dt=to_dt,
    )
