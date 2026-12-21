from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_pln_del_schema import (
    ProdPlnDelRequest,
    ProdPlnDelResponse,
)
from app.services.man.prod_pln_del_service import ProdPlnDelService


router = APIRouter(
    prefix="/man/prod/pln",
    tags=["MAN - 계획작업지시등록"],
)


@router.delete("/delete", response_model=ProdPlnDelResponse)
def prod_pln_delete(
    payload: ProdPlnDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdPlnDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )