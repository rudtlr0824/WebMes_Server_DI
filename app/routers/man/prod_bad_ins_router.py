from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_bad_ins_schema import (
    ProdBadInsRequest,
    ProdBadInsResponse,
)
from app.services.man.prod_bad_ins_service import ProdBadInsService


router = APIRouter(
    prefix="/man/prod/bad",
    tags=["MAN - 불량현황"],
)


@router.post("/create", response_model=ProdBadInsResponse)
def prod_bad_create(
    payload: ProdBadInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdBadInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
