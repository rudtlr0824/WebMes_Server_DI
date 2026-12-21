from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.per_regi_list_schema import PerRegiListResponse
from app.services.man.per_regi_list_service import PerRegiListService


router = APIRouter(
    prefix="/man/per/regi",
    tags=["MAN - 실적등록"],
)


@router.get("/list", response_model=PerRegiListResponse)
def per_regi_list(
    lot_div_no: str = Query(..., description="LOT 분할번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return PerRegiListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        lot_div_no=lot_div_no,
    )