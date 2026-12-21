from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.usr_grp_ins_service import UsrGrpInsService
from app.schemas.sys.usr_grp_ins_schema import (
    UsrGrpInsRequest,
    UsrGrpInsResponse,
)

router = APIRouter(
    prefix="/sys/user/group",
    tags=["SYS - 사용자관리"],
)


@router.post("", response_model=UsrGrpInsResponse)
def insert_group(
    payload: UsrGrpInsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    사용자 그룹(부서) 추가
    - JWT 필수
    """

    return UsrGrpInsService.insert_group(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],  # 토큰에 usrId 있어야 함
        payload=payload,
    )
