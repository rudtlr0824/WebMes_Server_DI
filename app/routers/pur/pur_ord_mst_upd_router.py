from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_mst_upd_schema import PurOrdMstUpdReq, PurOrdMstUpdRes
from app.services.pur.pur_ord_mst_upd_service import PurOrdMstUpdService

router = APIRouter(
    prefix="/pur/ord/mst",
    tags=["PUR - 발주서등록"],
)


@router.put("/{pur_ord_no}", response_model=PurOrdMstUpdRes)
def update_pur_ord_mst(
    pur_ord_no: str = Path(..., description="발주번호"),
    payload: PurOrdMstUpdReq = ...,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdMstUpdRes:
    return PurOrdMstUpdService.update_pur_ord_mst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        pur_ord_no=pur_ord_no,
        payload=payload,
    )
