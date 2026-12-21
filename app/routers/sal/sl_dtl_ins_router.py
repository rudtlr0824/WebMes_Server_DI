# app/routers/sal/sl_dtl_ins_router.py
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.sal.sl_dtl_ins_schema import SlDtlInsRequest, SlDtlInsResponse
from app.services.sal.sl_dtl_ins_service import SlDtlInsService

router = APIRouter(
    prefix="/sal/sl/dtl",
    tags=["SAL - 수주등록"],
)

@router.post("/insert", response_model=SlDtlInsResponse)
def insert_sl_dtl(
    payload: SlDtlInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> SlDtlInsResponse:
    return SlDtlInsService.insert_sl_dtl(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
