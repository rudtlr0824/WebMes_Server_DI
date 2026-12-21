from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_mold_upd_schema import (
    ProdMoldUpdRequest,
    ProdMoldUpdResponse,
)
from app.services.man.prod_mold_upd_service import ProdMoldUpdService


router = APIRouter(
    prefix="/man/prod/mold",
    tags=["MAN - 금형점검현황"],
)


@router.put("/update", response_model=ProdMoldUpdResponse)
def prod_mold_update(
    payload: ProdMoldUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdMoldUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
