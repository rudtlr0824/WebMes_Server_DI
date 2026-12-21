from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_mold_del_schema import (
    ProdMoldDelRequest,
    ProdMoldDelResponse,
)
from app.services.man.prod_mold_del_service import ProdMoldDelService


router = APIRouter(
    prefix="/man/prod/mold",
    tags=["MAN - 금형점검현황"],
)


@router.delete("/delete", response_model=ProdMoldDelResponse)
def prod_mold_delete(
    payload: ProdMoldDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdMoldDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
