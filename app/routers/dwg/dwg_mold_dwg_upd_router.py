from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_mold_dwg_upd_schema import (
    DwgMoldDwgUpdRequest,
    DwgMoldDwgUpdResponse,
)
from app.services.dwg.dwg_mold_dwg_upd_service import DwgMoldDwgUpdService


router = APIRouter(
    prefix="/dwg/mold/dwg",
    tags=["DWG - 금형도면관리"],
)


@router.put("/update", response_model=DwgMoldDwgUpdResponse)
def dwg_mold_dwg_update(
    payload: DwgMoldDwgUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgMoldDwgUpdService.update(
        db=db,
        chnl_cd=current_user["chnlCd"],
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
