from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.qlt.qlt_jaju_dtl_service import QltJajuDtlService
from app.schemas.qlt.qlt_jaju_dtl_schema import QltJajuDtlResponse


router = APIRouter(
    prefix="/qlt/jaju-dtl",
    tags=["QLT - 자주검사"],
)


@router.get("", response_model=QltJajuDtlResponse)
def get_qlt_jaju_dtl_list(
    itmCd: str,
    inspSelfClssCd: str,
    inspSelfDt: date,
    inspTpCd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = current_user.get("chnlCd")

    return QltJajuDtlService.get_qlt_jaju_dtl_list(
        db=db,
        chnl_cd=chnl_cd,
        itm_cd=itmCd,
        insp_self_clss_cd=inspSelfClssCd,
        insp_self_dt=inspSelfDt,
        insp_tp_cd=inspTpCd,
    )