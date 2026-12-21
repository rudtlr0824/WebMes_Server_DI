from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_co_mtrl_list_schema import PurOrdCoMtrlRes
from app.services.pur.pur_ord_co_mtrl_list_service import PurOrdCoMtrlService

router = APIRouter(
    prefix="/pur/ord/co/mtrl",
    tags=["PUR - 발주서등록"],
)


@router.get("/{sl_rlse_no}", response_model=PurOrdCoMtrlRes)
def pur_ord_co_mtrl_list(
    sl_rlse_no: str = Path(..., description="수주(출고)번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdCoMtrlRes:
    items = PurOrdCoMtrlService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        sl_rlse_no=sl_rlse_no,
    )
    return PurOrdCoMtrlRes(items=items)
