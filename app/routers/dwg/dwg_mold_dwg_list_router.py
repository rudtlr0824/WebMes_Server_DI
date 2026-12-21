from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.dwg.dwg_mold_dwg_list_schema import DwgMoldDwgListResponse
from app.services.dwg.dwg_mold_dwg_list_service import DwgMoldDwgListService


router = APIRouter(
    prefix="/dwg/mold/dwg",
    tags=["DWG - 금형도면관리"],
)


@router.get("/list", response_model=DwgMoldDwgListResponse)
def dwg_mold_dwg_list(
    mold_no: str | None = Query(None, description="금형코드(MOLD_CD, 선택)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return DwgMoldDwgListService.list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        mold_no=mold_no,
    )
