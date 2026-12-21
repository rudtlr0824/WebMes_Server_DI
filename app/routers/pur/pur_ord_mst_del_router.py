from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_ord_mst_del_schema import PurOrdMstDelRes
from app.services.pur.pur_ord_mst_del_service import PurOrdMstDelService

router = APIRouter(
    prefix="/pur/ord/mst",
    tags=["PUR - 발주서등록"],
)


@router.delete("/{pur_ord_no}", response_model=PurOrdMstDelRes)
def delete_pur_ord_mst(
    pur_ord_no: str = Path(..., description="발주번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurOrdMstDelRes:
    return PurOrdMstDelService.delete_pur_ord_mst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        pur_ord_no=pur_ord_no,
    )
