from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.mtrl_itm_upd_schema import (
    MtrlItmUpdRequest,
    MtrlItmUpdResponse,
)
from app.services.cd.mtrl_itm_upd_service import MtrlItmUpdService


router = APIRouter(
    prefix="/cd/mtrl/itm",
    tags=["CD - 제품마스터관리"],
)


@router.put("/update", response_model=MtrlItmUpdResponse)
def mtrl_itm_update(
    payload: MtrlItmUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MtrlItmUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )