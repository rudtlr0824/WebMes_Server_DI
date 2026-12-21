from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_pln_upd_schema import (
    ProdPlnUpdRequest,
    ProdPlnUpdResponse,
)
from app.services.man.prod_pln_upd_service import ProdPlnUpdService


router = APIRouter(
    prefix="/man/prod/pln",
    tags=["MAN - 계획작업지시등록"],
)


@router.put("/update", response_model=ProdPlnUpdResponse)
def prod_pln_update(
    payload: ProdPlnUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdPlnUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )