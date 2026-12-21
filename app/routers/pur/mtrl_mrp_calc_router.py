from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.mtrl_mrp_calc_schema import MtrlMrpCalcReq, MtrlMrpCalcRes
from app.services.pur.mtrl_mrp_calc_service import MtrlMrpCalcService

router = APIRouter(
    prefix="/pur/mtrl/mrp",
    tags=["PUR - 소요량계산"],
)


@router.post("/calc", response_model=MtrlMrpCalcRes)
def mtrl_mrp_calc(
    payload: MtrlMrpCalcReq,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> MtrlMrpCalcRes:
    return MtrlMrpCalcService.calc(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
    )
