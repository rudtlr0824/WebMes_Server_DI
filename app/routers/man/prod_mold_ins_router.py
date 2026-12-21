from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_mold_ins_schema import (
    ProdMoldInsRequest,
    ProdMoldInsResponse,
)
from app.services.man.prod_mold_ins_service import ProdMoldInsService


router = APIRouter(
    prefix="/man/prod/mold",
    tags=["MAN - 금형점검현황"],
)


@router.post("/create", response_model=ProdMoldInsResponse)
def prod_mold_create(
    payload: ProdMoldInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdMoldInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
