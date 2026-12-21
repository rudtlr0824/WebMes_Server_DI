from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.man.prod_result_list_schema import ProdResultListResponse
from app.services.man.prod_result_list_service import ProdResultListService


router = APIRouter(
    prefix="/man/prod-result",
    tags=["MAN - 생산 실적현황"],
)


@router.get(
    "/list",
    response_model=ProdResultListResponse,
    summary="생산 실적현황 조회",
    description="조회 기간에 해당하는 생산 실적현황을 조회합니다.",
)
def prod_result_list(
    fm_dt: str = Query(
        ...,
        alias="fmDt",
        description="조회 시작일자 YYYY-MM-DD",
    ),
    to_dt: str = Query(
        ...,
        alias="toDt",
        description="조회 종료일자 YYYY-MM-DD",
    ),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return ProdResultListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        fm_dt=fm_dt,
        to_dt=to_dt,
    )
