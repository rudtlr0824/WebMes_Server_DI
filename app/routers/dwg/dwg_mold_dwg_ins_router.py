from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_mold_dwg_ins_schema import (
    DwgMoldDwgInsRequest,
    DwgMoldDwgInsResponse,
)
from app.services.dwg.dwg_mold_dwg_ins_service import DwgMoldDwgInsService


router = APIRouter(
    prefix="/dwg/mold/dwg",
    tags=["DWG - 금형도면관리"],
)


@router.post("/create", response_model=DwgMoldDwgInsResponse)
def dwg_mold_dwg_create(
    payload: DwgMoldDwgInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgMoldDwgInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
