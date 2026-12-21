from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# ✅ 프로젝트 표준 DB
from app.db.session import get_db

# ✅ 프로젝트 표준 인증
from app.core.dependencies import get_current_user

# ✅ 서비스
from app.services.cd.day_off_upd_service import DayOffUpdateService

# ✅ 스키마
from app.schemas.cd.day_off_upd_schema import (
    DayOffUpdateRequest,
    DayOffUpdateResponse
)


router = APIRouter(
    prefix="/cd/day-off",
    tags=["Code - 휴무일관리"]
)


@router.put("", response_model=DayOffUpdateResponse)
def update_day_off(
    payload: DayOffUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    휴무일 수정
    """
    return DayOffUpdateService.update_day_off(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload
    )