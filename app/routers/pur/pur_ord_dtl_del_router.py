from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_dtl_del_schema import PurOrdDtlDelRes
from app.services.pur.pur_ord_dtl_del_service import PurOrdDtlDelService

router = APIRouter(
    prefix="/pur/ord/dtl",
    tags=["PUR - 발주서등록"],
)


@router.delete("/{pur_ord_no}/{pur_ord_seq}", response_model=PurOrdDtlDelRes)
def delete_pur_ord_dtl(
    pur_ord_no: str = Path(..., description="발주번호"),
    pur_ord_seq: int = Path(..., description="발주순번"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdDtlDelRes:
    return PurOrdDtlDelService.delete_dtl(
        db=db,
        chnl_cd=current_user["chnlCd"],
        pur_ord_no=pur_ord_no,
        pur_ord_seq=pur_ord_seq,
    )
