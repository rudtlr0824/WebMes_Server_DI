from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.mtrl_calc_dtl_list_schema import MtrlCalcDtlListReq, MtrlCalcDtlListRes
from app.services.pur.mtrl_calc_dtl_list_service import MtrlCalcDtlListService

router = APIRouter(
    prefix="/pur/mtrl/calc/dtl",
    tags=["PUR - 소요량계산"],
)


@router.get("/{sl_rlse_no}", response_model=MtrlCalcDtlListRes)
def mtrl_calc_dtl_list(
    sl_rlse_no: str = Path(..., description="수주(출고)번호"),
    a_sl_rlse_seq: Optional[str] = Query(None, description="수주순번 목록(선택, 콤마로 구분, 예: 1,2,3)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> MtrlCalcDtlListRes:
    seq_list = None
    if a_sl_rlse_seq:
        seq_list = [int(s.strip()) for s in a_sl_rlse_seq.split(",") if s.strip()]

    req = MtrlCalcDtlListReq(sl_rlse_no=sl_rlse_no, a_sl_rlse_seq=seq_list)

    items = MtrlCalcDtlListService.get_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        req=req,
    )
    return MtrlCalcDtlListRes(items=items)
