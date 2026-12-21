from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.rqst_upd_service import RqstUpdateService
from app.schemas.sys.rqst_upd_schema import (
    RqstUpdateRequest,
    RqstUpdateResponse,
)

router = APIRouter(
    prefix="/sys/request",
    tags=["SYS - 개발요청사항"],
)


@router.put("/{ntc_no}", response_model=RqstUpdateResponse)
def update_rqst(
    ntc_no: int,
    payload: RqstUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    개발요청사항 수정
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    return RqstUpdateService.update_rqst(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
        payload=payload,
        upd_usr_id=current_user["usrId"],  
    )
