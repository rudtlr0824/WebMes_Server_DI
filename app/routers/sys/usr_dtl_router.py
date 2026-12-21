from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.usr_dtl_service import UsrDtlService
from app.schemas.sys.usr_dtl_schema import UsrDtlResponse

router = APIRouter(
    prefix="/sys/user",
    tags=["SYS - 사용자관리"],
)


@router.get("/{usr_id}", response_model=UsrDtlResponse)
def get_user_detail(
    usr_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    사용자 상세 조회
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    return UsrDtlService.get_usr_detail(
        db=db,
        chnl_cd=current_user["chnlCd"],
        usr_id=usr_id,
    )
