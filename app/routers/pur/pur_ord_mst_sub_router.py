from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_mst_sub_schema import PurOrdMstSubRes
from app.services.pur.pur_ord_mst_sub_service import PurOrdMstSubService

router = APIRouter(
    prefix="/pur/ord/mst/sub",
    tags=["PUR - 발주서등록"],
)


@router.get("/{pur_ord_no}", response_model=PurOrdMstSubRes)
def pur_ord_mst_sub(
    pur_ord_no: str = Path(..., description="발주번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdMstSubRes:
    item = PurOrdMstSubService.get_item(
        db=db,
        chnl_cd=current_user["chnlCd"],
        pur_ord_no=pur_ord_no,
    )
    return PurOrdMstSubRes(item=item)
