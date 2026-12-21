from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_dwg_dtl_list_schema import ManItmDwgDtlListResponse
from app.services.dwg.dwg_itm_dwg_dtl_list_service import ManItmDwgDtlListService


router = APIRouter(
    prefix="/dwg/itm/dwg",
    tags=["DWG - 품목도면관리"],
)


@router.get("/dtl/list", response_model=ManItmDwgDtlListResponse)
def man_itm_dwg_dtl_list(
    itm_cd: str = Query(..., description="품목코드(ITM_CD)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ManItmDwgDtlListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
    )
