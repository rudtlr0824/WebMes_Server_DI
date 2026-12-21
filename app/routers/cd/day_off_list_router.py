from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# ✅ 프로젝트 표준 DB
from app.db.session import get_db

# ✅ 프로젝트 표준 인증
from app.core.dependencies import get_current_user

# ✅ 서비스
from app.services.cd.day_off_list_service import DayOffListService

# ✅ 스키마
from app.schemas.cd.day_off_list_schema import DayOffListResponse


router = APIRouter(
    prefix="/cd/day-off",
    tags=["Code - 휴무일관리"]
)


@router.get("", response_model=DayOffListResponse)
def get_day_off_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    휴무일 목록 조회
    """
    return DayOffListService.get_day_off_list(
        db=db,
        chnl_cd=current_user["chnlCd"]
    )