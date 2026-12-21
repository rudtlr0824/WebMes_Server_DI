from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_bad_del_schema import (
    ProdBadDelRequest,
    ProdBadDelResponse,
)
from app.services.man.prod_bad_del_service import ProdBadDelService


router = APIRouter(
    prefix="/man/prod/bad",
    tags=["MAN - 불량현황"],
)


@router.delete("/delete", response_model=ProdBadDelResponse)
def prod_bad_delete(
    payload: ProdBadDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdBadDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
