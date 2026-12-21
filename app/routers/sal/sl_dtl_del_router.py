from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_dtl_del_schema import SlDtlDelResponse
from app.services.sal.sl_dtl_del_service import SlDtlDelService


router = APIRouter(
    prefix="/sal/sl/dtl",
    tags=["SAL - 수주등록"],
)


@router.delete("/{sl_rlse_no}/{sl_rlse_seq}", response_model=SlDtlDelResponse)
def delete_sl_dtl(
    sl_rlse_no: str = Path(..., description="수주번호"),
    sl_rlse_seq: int = Path(..., description="수주순번"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> SlDtlDelResponse:
    return SlDtlDelService.delete_dtl(
        db=db,
        chnl_cd=current_user["chnlCd"],
        sl_rlse_no=sl_rlse_no,
        sl_rlse_seq=sl_rlse_seq,
    )