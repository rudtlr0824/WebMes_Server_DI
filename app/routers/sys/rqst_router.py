from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.rqst_service import RqstService
from app.schemas.sys.rqst_schema import RqstListResponse

router = APIRouter(
    prefix="/sys/request",
    tags=["SYS - 개발요청사항"],
)


@router.get("", response_model=RqstListResponse)
def get_rqst_list(
    fm_dt: date | None = None,
    to_dt: date | None = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    개발요청사항 목록 조회
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    return RqstService.get_rqst_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        fm_dt=fm_dt,
        to_dt=to_dt,
    )
