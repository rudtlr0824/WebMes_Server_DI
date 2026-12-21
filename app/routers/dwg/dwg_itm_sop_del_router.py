from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_sop_del_schema import (
    DwgItmSopDelRequest,
    DwgItmSopDelResponse,
)
from app.services.dwg.dwg_itm_sop_del_service import DwgItmSopDelService


router = APIRouter(
    prefix="/dwg/itm/sop",
    tags=["DWG - 품목도면관리"],
)


@router.delete("/delete", response_model=DwgItmSopDelResponse)
def dwg_itm_sop_delete(
    payload: DwgItmSopDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgItmSopDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
