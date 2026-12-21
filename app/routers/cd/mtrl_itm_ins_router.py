from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.mtrl_itm_ins_schema import (
    MtrlItmInsRequest,
    MtrlItmInsResponse,
)
from app.services.cd.mtrl_itm_ins_service import MtrlItmInsService


router = APIRouter(
    prefix="/cd/mtrl/itm",
    tags=["CD - 제품마스터관리"],
)


@router.post("/create", response_model=MtrlItmInsResponse)
def mtrl_itm_create(
    payload: MtrlItmInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MtrlItmInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )