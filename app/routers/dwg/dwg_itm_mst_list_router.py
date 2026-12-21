from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_itm_mst_list_schema import ManItmMstListResponse
from app.services.dwg.dwg_itm_mst_list_service import ManItmMstListService


router = APIRouter(
    prefix="/dwg/itm/mst",
    tags=["DWG - 품목도면관리"],
)


@router.get("/list", response_model=ManItmMstListResponse)
def man_itm_mst_list(
    itm_grp_clss_cd: str | None = Query(None, description="품목분류코드(선택)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ManItmMstListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_grp_clss_cd=itm_grp_clss_cd,
    )
