from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_dtl_ins_schema import PurOrdDtlInsReq, PurOrdDtlInsRes
from app.services.pur.pur_ord_dtl_ins_service import PurOrdDtlInsService

router = APIRouter(
    prefix="/pur/ord/dtl",
    tags=["PUR - 발주서등록"],
)


@router.post("/insert", response_model=PurOrdDtlInsRes)
def insert_pur_ord_dtl(
    payload: PurOrdDtlInsReq,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdDtlInsRes:
    return PurOrdDtlInsService.insert_pur_ord_dtl(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
