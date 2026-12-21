from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# ✅ 프로젝트 표준 DB
from app.db.session import get_db

# ✅ 프로젝트 표준 인증
from app.core.dependencies import get_current_user

# ✅ 서비스
from app.services.cd.day_off_ins_service import DayOffInsertService

# ✅ 스키마
from app.schemas.cd.day_off_ins_schema import (
    DayOffInsertRequest,
    DayOffInsertResponse
)


router = APIRouter(
    prefix="/cd/day-off",
    tags=["Code - 휴무일관리"]
)


@router.post("", response_model=DayOffInsertResponse)
def insert_day_off(
    payload: DayOffInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    휴무일 등록
    """
    return DayOffInsertService.insert_day_off(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload
    )