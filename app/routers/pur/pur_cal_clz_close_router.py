from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user

from app.schemas.pur.pur_cal_clz_close_schema import PurCalClzCloseReq, PurCalClzCloseRes
from app.services.pur.pur_cal_clz_close_service import PurCalClzCloseService

router = APIRouter(
    prefix="/pur/cal/clz",
    tags=["PUR - 매입정산마감"],
)


@router.post("/close", response_model=PurCalClzCloseRes)
def close_pur_cal_clz(
    payload: PurCalClzCloseReq,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> PurCalClzCloseRes:
    return PurCalClzCloseService.close(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
