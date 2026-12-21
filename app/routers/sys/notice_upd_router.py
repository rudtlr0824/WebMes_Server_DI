from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.notice_upd_service import NoticeUpdService
from app.schemas.sys.notice_upd_schema import (
    NoticeUpdateRequest,
    NoticeUpdateResponse,
)

router = APIRouter(
    prefix="/sys/notice",
    tags=["SYS - 공지사항"],
)


@router.put(
    "/{ntc_no}",
    response_model=NoticeUpdateResponse
)
def update_notice(
    ntc_no: int,
    payload: NoticeUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    공지사항 수정
    - JWT 필수
    - 작성자/관리자만 허용 (권한 체크는 추후)
    """

    return NoticeUpdService.update_notice(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
        upd_usr_id=current_user["usrId"],
        payload=payload,
    )
