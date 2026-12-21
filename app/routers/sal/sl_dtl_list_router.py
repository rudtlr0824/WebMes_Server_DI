from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_dtl_list_schema import SlDtlListRes
from app.services.sal.sl_dtl_list_service import SlDtlListService

router = APIRouter(
    prefix="/sal/sl/dtl",
    tags=["SAL - 수주등록"],
)

@router.get("/{sl_rlse_no}", response_model=SlDtlListRes)
def sl_dtl_list(
    sl_rlse_no: str = Path(..., description="수주번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> SlDtlListRes:
    items = SlDtlListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],  # ✅ 로그인에서 가져옴
        sl_rlse_no=sl_rlse_no,
    )
    return SlDtlListRes(items=items)