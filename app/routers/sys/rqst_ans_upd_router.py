from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sys.rqst_ans_upd_schema import (
    RqstAnsUpdateRequest,
    RqstAnsUpdateResponse,
)
from app.services.sys.rqst_ans_upd_service import RqstAnsUpdateService


router = APIRouter(
    prefix="/sys/request",
    tags=["SYS - 개발요청사항"],
)


@router.put(
    "/{ntc_no}/answer",
    response_model=RqstAnsUpdateResponse,
)
def update_rqst_answer(
    ntc_no: int,
    payload: RqstAnsUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    개발요청사항 답변 저장
    - JWT 필수
    - 채널코드/수정자: 토큰에서 추출
    """

    return RqstAnsUpdateService.update_rqst_answer(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
        payload=payload,
        upd_usr_id=current_user["usrId"],
    )
