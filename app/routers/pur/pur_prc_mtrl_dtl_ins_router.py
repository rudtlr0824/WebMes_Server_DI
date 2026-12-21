from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_prc_mtrl_dtl_ins_schema import PurPrcMtrlDtlInsReq, PurPrcMtrlDtlInsRes
from app.services.pur.pur_prc_mtrl_dtl_ins_service import PurPrcMtrlDtlInsService

router = APIRouter(
    prefix="/pur/prc/mtrl/dtl/insert",
    tags=["PUR - 매입단가관리"],
)


@router.post("", response_model=PurPrcMtrlDtlInsRes)
def insert_pur_prc_mtrl_dtl(
    payload: PurPrcMtrlDtlInsReq,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurPrcMtrlDtlInsRes:
    return PurPrcMtrlDtlInsService.insert(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
