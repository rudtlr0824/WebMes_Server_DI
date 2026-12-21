from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_dwg_dtl_del_schema import (
    ManItmDwgDtlDelRequest,
    ManItmDwgDtlDelResponse,
)
from app.services.dwg.dwg_itm_dwg_dtl_del_service import ManItmDwgDtlDelService


router = APIRouter(
    prefix="/dwg/itm/dwg",
    tags=["DWG - 품목도면관리"],
)


@router.delete("/dtl/delete", response_model=ManItmDwgDtlDelResponse)
def man_itm_dwg_dtl_delete(
    payload: ManItmDwgDtlDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ManItmDwgDtlDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
