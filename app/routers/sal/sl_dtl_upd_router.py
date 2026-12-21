from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_dtl_upd_schema import SlDtlUpdRequest, SlDtlUpdResponse
from app.services.sal.sl_dtl_upd_service import SlDtlUpdService


router = APIRouter(
    prefix="/sal/sl/dtl",
    tags=["SAL - 수주등록"],
)


@router.put("/{sl_rlse_no}/{sl_rlse_seq}", response_model=SlDtlUpdResponse)
def update_sl_dtl(
    sl_rlse_no: str = Path(..., description="수주번호"),
    sl_rlse_seq: int = Path(..., description="수주순번"),
    payload: SlDtlUpdRequest = ...,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> SlDtlUpdResponse:
    return SlDtlUpdService.update_dtl(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        sl_rlse_no=sl_rlse_no,
        sl_rlse_seq=sl_rlse_seq,
        payload=payload,
    )