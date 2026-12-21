from __future__ import annotations

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_dtl_list_schema import PurOrdDtlRes
from app.services.pur.pur_ord_dtl_list_service import PurOrdDtlService

router = APIRouter(
    prefix="/pur/ord/dtl",
    tags=["PUR - 발주서등록"],
)


@router.get("/{pur_ord_no}", response_model=PurOrdDtlRes)
def pur_ord_dtl_list(
    pur_ord_no: str = Path(..., description="발주번호"),
    pur_co_cd: str | None = Query(None, description="매입처코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdDtlRes:
    items = PurOrdDtlService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],  # ✅ 로그인에서 가져옴
        pur_ord_no=pur_ord_no,
        pur_co_cd=pur_co_cd,
    )
    return PurOrdDtlRes(items=items)
