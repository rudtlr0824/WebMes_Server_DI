from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_sop_list_schema import DwgItmSopListResponse
from app.services.dwg.dwg_itm_sop_list_service import DwgItmSopListService


router = APIRouter(
    prefix="/dwg/itm/sop",
    tags=["DWG - 품목도면관리"],
)


@router.get("/list", response_model=DwgItmSopListResponse)
def dwg_itm_sop_list(
    itm_cd: str = Query(..., description="품목코드(ITM_CD)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgItmSopListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
    )
