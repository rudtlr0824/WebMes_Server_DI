from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_mst_upd_schema import SlMstUpdRequest, SlMstUpdResponse
from app.services.sal.sl_mst_upd_service import SlMstUpdService

router = APIRouter(
    prefix="/sal/sl/mst",
    tags=["SAL - 수주등록"],
)

@router.put("/{sl_rlse_no}", response_model=SlMstUpdResponse)
def update_sl_mst(
    sl_rlse_no: str = Path(..., description="수주번호"),
    payload: SlMstUpdRequest = ...,   # ✅ body 필수
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    # path로 받은 번호를 body에 주입(서비스가 payload.sl_rlse_no를 쓰는 구조라서)

    return SlMstUpdService.update_sl_mst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        sl_rlse_no=sl_rlse_no,  
        payload=payload,
    )