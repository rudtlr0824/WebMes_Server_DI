from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.usr_list_service import UsrListService
from app.schemas.sys.usr_list_schema import UsrListResponse

router = APIRouter(
    prefix="/sys/user",
    tags=["SYS - 사용자관리"],
)


@router.get("", response_model=UsrListResponse)
def get_user_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    사용자 관리 목록 조회 (그룹 + 사용자 트리)
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    return UsrListService.get_usr_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
    )
