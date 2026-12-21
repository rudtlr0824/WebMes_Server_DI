from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.qlt.qlt_jaju_ins_service import QltJajuInsService
from app.schemas.qlt.qlt_jaju_ins_schema import (
    QltJajuInsRequest,
    QltJajuInsResponse,
)


router = APIRouter(
    prefix="/qlt/jaju",
    tags=["QLT - 자주검사"],
)


@router.post("", response_model=QltJajuInsResponse)
def insert_qlt_jaju(
    req: QltJajuInsRequest,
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

    return QltJajuInsService.insert_qlt_jaju(
        db=db,
        chnl_cd=chnl_cd,
        usr_id=usr_id,
        req=req,
    )