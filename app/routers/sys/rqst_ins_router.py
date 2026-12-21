from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.rqst_ins_service import RqstInsertService
from app.schemas.sys.rqst_ins_schema import (
    RqstInsertRequest,
    RqstInsertResponse,
)

router = APIRouter(
    prefix="/sys/request",
    tags=["SYS - 개발요청사항"],
)


@router.post("", response_model=RqstInsertResponse)
def insert_rqst(
    payload: RqstInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    개발요청사항 등록
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    return RqstInsertService.insert_rqst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        payload=payload,
        login_usr_id=current_user["usrId"],  # 또는 usrId
    )
