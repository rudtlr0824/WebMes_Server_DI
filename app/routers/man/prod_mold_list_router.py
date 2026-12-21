from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_mold_list_schema import ProdMoldListResponse
from app.services.man.prod_mold_list_service import ProdMoldListService


router = APIRouter(
    prefix="/man/prod/mold",
    tags=["MAN - 금형점검현황"],
)


@router.get("/list", response_model=ProdMoldListResponse)
def prod_mold_list(
    proc_lot_no: str = Query(..., description="공정 LOT 번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdMoldListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        proc_lot_no=proc_lot_no,
    )
