from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_mst_ins_schema import PurOrdMstInsReq, PurOrdMstInsRes
from app.services.pur.pur_ord_mst_ins_service import PurOrdMstInsService

router = APIRouter(
    prefix="/pur/ord/mst/insert",
    tags=["PUR - 발주서등록"],
)


@router.post("", response_model=PurOrdMstInsRes)
def insert_pur_ord_mst(
    payload: PurOrdMstInsReq,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdMstInsRes:
    return PurOrdMstInsService.insert_pur_ord_mst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
