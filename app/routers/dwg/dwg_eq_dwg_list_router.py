from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_eq_dwg_list_schema import DwgEqDwgListResponse
from app.services.dwg.dwg_eq_dwg_list_service import DwgEqDwgListService


router = APIRouter(
    prefix="/dwg/eq/dwg",
    tags=["DWG - 설비도면관리"],
)


@router.get("/list", response_model=DwgEqDwgListResponse)
def dwg_eq_dwg_list(
    prod_eq_no: str | None = Query(None, description="설비번호(EQ_CD, 선택)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgEqDwgListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        prod_eq_no=prod_eq_no,
    )
