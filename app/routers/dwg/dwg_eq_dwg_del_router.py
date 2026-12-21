from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_eq_dwg_del_schema import (
    DwgEqDwgDelRequest,
    DwgEqDwgDelResponse,
)
from app.services.dwg.dwg_eq_dwg_del_service import DwgEqDwgDelService


router = APIRouter(
    prefix="/dwg/eq/dwg",
    tags=["DWG - 설비도면관리"],
)


@router.delete("/delete", response_model=DwgEqDwgDelResponse)
def dwg_eq_dwg_delete(
    payload: DwgEqDwgDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgEqDwgDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
