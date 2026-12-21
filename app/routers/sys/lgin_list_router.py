from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.lgin_list_service import LginListService
from app.schemas.sys.lgin_list_schema import LginListResponse

router = APIRouter(
    prefix="/sys/login",
    tags=["SYS - 로그인관리"],
)


@router.get("", response_model=LginListResponse)
def get_lgin_list(
    fm_dt: date,
    to_dt: date,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    로그인 현황 조회
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    return LginListService.get_lgin_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        fm_dt=fm_dt,
        to_dt=to_dt,
    )
