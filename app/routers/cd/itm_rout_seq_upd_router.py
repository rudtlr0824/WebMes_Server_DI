from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.itm_rout_seq_upd_schema import (
    ItmRoutSeqUpdRequest,
    ItmRoutSeqUpdResponse,
)
from app.services.cd.itm_rout_seq_upd_service import ItmRoutSeqUpdService


router = APIRouter(
    prefix="/cd/itm/rout",
    tags=["CD - 제품마스터관리"],
)


@router.put("/seq-update", response_model=ItmRoutSeqUpdResponse)
def itm_rout_seq_update(
    payload: ItmRoutSeqUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRoutSeqUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )