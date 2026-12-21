from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_mst_del_schema import SlMstDelResponse
from app.services.sal.sl_mst_del_service import SlMstDelService

router = APIRouter(
    prefix="/sal/sl/mst",
    tags=["SAL - 수주등록"],
)

@router.delete("/{sl_rlse_no}", response_model=SlMstDelResponse)
def delete_sl_mst(
    sl_rlse_no: str = Path(..., description="수주번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return SlMstDelService.delete_sl_mst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        sl_rlse_no=sl_rlse_no,
    )