from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.itm_rout_upd_schema import (
    ItmRoutUpdRequest,
    ItmRoutUpdResponse,
)
from app.services.cd.itm_rout_upd_service import ItmRoutUpdService


router = APIRouter(
    prefix="/cd/itm/rout",
    tags=["CD - 제품마스터관리"],
)


@router.put("/update", response_model=ItmRoutUpdResponse)
def itm_rout_update(
    payload: ItmRoutUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRoutUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )