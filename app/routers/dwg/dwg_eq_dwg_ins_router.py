from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_eq_dwg_ins_schema import (
    DwgEqDwgInsRequest,
    DwgEqDwgInsResponse,
)
from app.services.dwg.dwg_eq_dwg_ins_service import DwgEqDwgInsService


router = APIRouter(
    prefix="/dwg/eq/dwg",
    tags=["DWG - 설비도면관리"],
)


@router.post("/create", response_model=DwgEqDwgInsResponse)
def dwg_eq_dwg_create(
    payload: DwgEqDwgInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgEqDwgInsService.create(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
