from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_eq_dwg_upd_schema import (
    DwgEqDwgUpdRequest,
    DwgEqDwgUpdResponse,
)
from app.services.dwg.dwg_eq_dwg_upd_service import DwgEqDwgUpdService


router = APIRouter(
    prefix="/dwg/eq/dwg",
    tags=["DWG - 설비도면관리"],
)


@router.put("/update", response_model=DwgEqDwgUpdResponse)
def dwg_eq_dwg_update(
    payload: DwgEqDwgUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgEqDwgUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
