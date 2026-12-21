from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_pln_ins_schema import (
    ProdPlnInsRequest,
    ProdPlnInsResponse,
)
from app.services.man.prod_pln_ins_service import ProdPlnInsService


router = APIRouter(
    prefix="/man/prod/pln",
    tags=["MAN - 계획작업지시등록"],
)


@router.post("/create", response_model=ProdPlnInsResponse)
def prod_pln_create(
    payload: ProdPlnInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdPlnInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )