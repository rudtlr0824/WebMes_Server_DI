from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.itm_rout_del_schema import (
    ItmRoutDelRequest,
    ItmRoutDelResponse,
)
from app.services.cd.itm_rout_del_service import ItmRoutDelService


router = APIRouter(
    prefix="/cd/itm/rout",
    tags=["CD - 제품마스터관리"],
)


@router.delete("/delete", response_model=ItmRoutDelResponse)
def itm_rout_delete(
    payload: ItmRoutDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ItmRoutDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )