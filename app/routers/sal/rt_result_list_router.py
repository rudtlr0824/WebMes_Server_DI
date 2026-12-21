from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.rt_result_list_schema import RtResultListResponse
from app.services.sal.rt_result_list_service import RtResultListService


router = APIRouter(
    prefix="/sal/rt/result",
    tags=["SAL - 반품현황"],
)


@router.get("/list", response_model=RtResultListResponse)
def rt_result_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return RtResultListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )