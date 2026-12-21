from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_bad_upd_schema import (
    ProdBadUpdRequest,
    ProdBadUpdResponse,
)
from app.services.man.prod_bad_upd_service import ProdBadUpdService


router = APIRouter(
    prefix="/man/prod/bad",
    tags=["MAN - 불량현황"],
)


@router.put("/update", response_model=ProdBadUpdResponse)
def prod_bad_update(
    payload: ProdBadUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdBadUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
