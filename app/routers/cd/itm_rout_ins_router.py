from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.itm_rout_ins_schema import (
    ItmRoutInsRequest,
    ItmRoutInsResponse,
)
from app.services.cd.itm_rout_ins_service import ItmRoutInsService


router = APIRouter(
    prefix="/cd/itm/rout",
    tags=["CD - 제품마스터관리"],
)


@router.post("/create", response_model=ItmRoutInsResponse)
def itm_rout_create(
    payload: ItmRoutInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRoutInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )