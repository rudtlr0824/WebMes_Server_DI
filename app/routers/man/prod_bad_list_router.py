from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_bad_list_schema import ProdBadListResponse
from app.services.man.prod_bad_list_service import ProdBadListService


router = APIRouter(
    prefix="/man/prod/bad",
    tags=["MAN - 불량현황"],
)


@router.get("/list", response_model=ProdBadListResponse)
def prod_bad_list(
    proc_lot_no: str = Query(..., description="공정 LOT 번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdBadListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        proc_lot_no=proc_lot_no,
    )
