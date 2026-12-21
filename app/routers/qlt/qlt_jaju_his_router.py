from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.qlt.qlt_jaju_his_service import QltJajuHisService
from app.schemas.qlt.qlt_jaju_his_schema import QltJajuHisResponse


router = APIRouter(
    prefix="/qlt/jaju-his",
    tags=["QLT - 자주검사"],
)


@router.get("", response_model=QltJajuHisResponse)
def get_qlt_jaju_his_list(
    fmDt: date,
    toDt: date,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = current_user.get("chnlCd")

    return QltJajuHisService.get_qlt_jaju_his_list(
        db=db,
        chnl_cd=chnl_cd,
        fm_dt=fmDt,
        to_dt=toDt,
    )