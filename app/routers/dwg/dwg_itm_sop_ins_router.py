from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_sop_ins_schema import (
    DwgItmSopInsRequest,
    DwgItmSopInsResponse,
)
from app.services.dwg.dwg_itm_sop_ins_service import DwgItmSopInsService


router = APIRouter(
    prefix="/dwg/itm/sop",
    tags=["DWG - 품목도면관리"],
)


@router.post("/create", response_model=DwgItmSopInsResponse)
def dwg_itm_sop_create(
    payload: DwgItmSopInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgItmSopInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
