from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_idle_del_schema import (
    ProdIdleDelRequest,
    ProdIdleDelResponse,
)
from app.services.man.prod_idle_del_service import ProdIdleDelService


router = APIRouter(
    prefix="/man/prod/idle",
    tags=["MAN - 비가동현황"],
)


@router.delete("/delete", response_model=ProdIdleDelResponse)
def prod_idle_delete(
    payload: ProdIdleDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdIdleDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
