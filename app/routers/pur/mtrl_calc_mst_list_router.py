from __future__ import annotations

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.mtrl_calc_mst_list_schema import MtrlCalcMstListRes
from app.services.pur.mtrl_calc_mst_list_service import MtrlCalcMstListService

router = APIRouter(
    prefix="/pur/mtrl/calc/mst",
    tags=["PUR - 소요량계산"],
)


@router.get("/{sl_rlse_no}", response_model=MtrlCalcMstListRes)
def mtrl_calc_mst_list(
    sl_rlse_no: str = Path(..., description="수주(출고)번호"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> MtrlCalcMstListRes:
    items = MtrlCalcMstListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        sl_rlse_no=sl_rlse_no,
    )
    return MtrlCalcMstListRes(items=items)
