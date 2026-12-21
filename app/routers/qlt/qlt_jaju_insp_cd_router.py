from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.qlt.qlt_jaju_insp_cd_service import QltJajuInspCdService
from app.schemas.qlt.qlt_jaju_insp_cd_schema import QltJajuInspCdResponse


router = APIRouter(
    prefix="/qlt/jaju-insp-cd",
    tags=["QLT - 자주검사 항목관리"],
)


@router.get("", response_model=QltJajuInspCdResponse)
def get_qlt_jaju_insp_cd_list(
    itmCd: str,
    inspTpCd: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = current_user.get("chnlCd")

    return QltJajuInspCdService.get_qlt_jaju_insp_cd_list(
        db=db,
        chnl_cd=chnl_cd,
        itm_cd=itmCd,
        insp_tp_cd=inspTpCd,
    )