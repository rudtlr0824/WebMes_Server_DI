from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.itm_rout_list_schema import ItmRoutListResponse
from app.services.cd.itm_rout_list_service import ItmRoutListService


router = APIRouter(
    prefix="/cd/itm/rout",
    tags=["CD - 제품마스터관리"],
)


@router.get("/list", response_model=ItmRoutListResponse)
def itm_rout_list(
    itm_cd: str = Query(..., description="품목코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRoutListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
    )