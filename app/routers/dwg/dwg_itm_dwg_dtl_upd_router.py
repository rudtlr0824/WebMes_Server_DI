from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_dwg_dtl_upd_schema import (
    ManItmDwgDtlUpdRequest,
    ManItmDwgDtlUpdResponse,
)
from app.services.dwg.dwg_itm_dwg_dtl_upd_service import ManItmDwgDtlUpdService


router = APIRouter(
    prefix="/dwg/itm/dwg",
    tags=["DWG - 품목도면관리"],
)


@router.put("/dtl/update", response_model=ManItmDwgDtlUpdResponse)
def man_itm_dwg_dtl_update(
    payload: ManItmDwgDtlUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ManItmDwgDtlUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
