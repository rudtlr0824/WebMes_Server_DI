from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_idle_ins_schema import (
    ProdIdleInsRequest,
    ProdIdleInsResponse,
)
from app.services.man.prod_idle_ins_service import ProdIdleInsService


router = APIRouter(
    prefix="/man/prod/idle",
    tags=["MAN - 비가동현황"],
)


@router.post("/create", response_model=ProdIdleInsResponse)
def prod_idle_create(
    payload: ProdIdleInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdIdleInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
