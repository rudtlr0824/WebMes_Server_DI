from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_mtrl_list_schema import PurOrdMtrlRes
from app.services.pur.pur_ord_mtrl_list_service import PurOrdMtrlService

router = APIRouter(
    prefix="/pur/ord/mtrl",
    tags=["PUR - 발주서등록"],
)


@router.get("/{sl_rlse_no}/{co_no}", response_model=PurOrdMtrlRes)
def pur_ord_mtrl_list(
    sl_rlse_no: str = Path(..., description="수주(출고)번호"),
    co_no: str = Path(..., description="매입처코드"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdMtrlRes:
    items = PurOrdMtrlService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        sl_rlse_no=sl_rlse_no,
        co_no=co_no,
    )
    return PurOrdMtrlRes(items=items)
