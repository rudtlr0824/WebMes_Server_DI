from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.mtrl_itm_list_schema import MtrlItmListResponse
from app.services.cd.mtrl_itm_list_service import MtrlItmListService


router = APIRouter(
    prefix="/cd/mtrl/itm",
    tags=["CD - 제품마스터관리"],
)


@router.get("/list", response_model=MtrlItmListResponse)
def mtrl_itm_list(
    itm_cd: str = Query(..., description="품목코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MtrlItmListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        itm_cd=itm_cd,
    )