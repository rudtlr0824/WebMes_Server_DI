from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_idle_upd_schema import (
    ProdIdleUpdRequest,
    ProdIdleUpdResponse,
)
from app.services.man.prod_idle_upd_service import ProdIdleUpdService


router = APIRouter(
    prefix="/man/prod/idle",
    tags=["MAN - 비가동현황"],
)


@router.put("/update", response_model=ProdIdleUpdResponse)
def prod_idle_update(
    payload: ProdIdleUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdIdleUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
