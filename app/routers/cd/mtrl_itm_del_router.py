from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.cd.mtrl_itm_del_schema import (
    MtrlItmDelRequest,
    MtrlItmDelResponse,
)
from app.services.cd.mtrl_itm_del_service import MtrlItmDelService


router = APIRouter(
    prefix="/cd/mtrl/itm",
    tags=["CD - 제품마스터관리"],
)


@router.delete("/delete", response_model=MtrlItmDelResponse)
def mtrl_itm_delete(
    payload: MtrlItmDelRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return MtrlItmDelService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )