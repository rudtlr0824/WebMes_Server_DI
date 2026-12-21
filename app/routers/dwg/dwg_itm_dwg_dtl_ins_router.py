from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_dwg_dtl_ins_schema import (
    ManItmDwgDtlInsRequest,
    ManItmDwgDtlInsResponse,
)
from app.services.dwg.dwg_itm_dwg_dtl_ins_service import ManItmDwgDtlInsService


router = APIRouter(
    prefix="/dwg/itm/dwg",
    tags=["DWG - 품목도면관리"],
)


@router.post("/dtl/create", response_model=ManItmDwgDtlInsResponse)
def man_itm_dwg_dtl_create(
    payload: ManItmDwgDtlInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ManItmDwgDtlInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
