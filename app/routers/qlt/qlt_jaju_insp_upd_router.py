from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.qlt.qlt_jaju_insp_upd_service import QltJajuInspUpdService
from app.schemas.qlt.qlt_jaju_insp_upd_schema import (
    QltJajuInspUpdRequest,
    QltJajuInspUpdResponse,
)


router = APIRouter(
    prefix="/qlt/jaju-insp-upd",
    tags=["QLT - 자주검사 항목관리"],
)


@router.put("", response_model=QltJajuInspUpdResponse)
def update_qlt_jaju_insp(
    req: QltJajuInspUpdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    chnl_cd = (
        current_user.get("chnlCd")
        or current_user.get("CHNL_CD")
        or current_user.get("chnl_cd")
    )

    usr_id = (
        current_user.get("usrId")
        or current_user.get("USR_ID")
        or current_user.get("usr_id")
        or current_user.get("sub")
        or "sy"
    )

    if not chnl_cd:
        raise HTTPException(status_code=401, detail="토큰에서 CHNL_CD를 찾을 수 없습니다.")

    if not usr_id:
        raise HTTPException(status_code=401, detail="토큰에서 사용자 ID를 찾을 수 없습니다.")

    return QltJajuInspUpdService.update_qlt_jaju_insp(
        db=db,
        chnl_cd=chnl_cd,
        usr_id=usr_id,
        req=req,
    )