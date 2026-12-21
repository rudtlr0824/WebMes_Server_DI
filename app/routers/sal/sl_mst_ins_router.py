from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_mst_ins_schema import SlMstInsReq, SlMstInsRes
from app.services.sal.sl_mst_ins_service import SlMstInsService

router = APIRouter(
    prefix="/sal/sl/mst/insert",
    tags=["SAL - 수주등록"],
)

@router.post("", response_model=SlMstInsRes)
def insert_sl_mst(
    payload: SlMstInsReq,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> SlMstInsRes:
    return SlMstInsService.insert_sl_mst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )