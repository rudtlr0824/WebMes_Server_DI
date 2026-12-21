from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_sop_upd_schema import (
    DwgItmSopUpdRequest,
    DwgItmSopUpdResponse,
)
from app.services.dwg.dwg_itm_sop_upd_service import DwgItmSopUpdService


router = APIRouter(
    prefix="/dwg/itm/sop",
    tags=["DWG - 품목도면관리"],
)


@router.put("/update", response_model=DwgItmSopUpdResponse)
def dwg_itm_sop_update(
    payload: DwgItmSopUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgItmSopUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
