from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_mold_dwg_del_schema import (
    DwgMoldDwgDelRequest,
    DwgMoldDwgDelResponse,
)
from app.services.dwg.dwg_mold_dwg_del_service import DwgMoldDwgDelService


router = APIRouter(
    prefix="/dwg/mold/dwg",
    tags=["DWG - 금형도면관리"],
)


@router.delete("/delete", response_model=DwgMoldDwgDelResponse)
def dwg_mold_dwg_delete(
    payload: DwgMoldDwgDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgMoldDwgDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
