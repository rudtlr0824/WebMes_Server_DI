from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.notice_ins_service import NoticeInsService
from app.schemas.sys.notice_ins_schema import (
    NoticeInsertRequest,
    NoticeInsertResponse,
)

router = APIRouter(
    prefix="/sys/notice",
    tags=["SYS - 공지사항"],
)


@router.post(
    "",
    response_model=NoticeInsertResponse
)
def insert_notice(
    payload: NoticeInsertRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    공지사항 등록
    - JWT 필수
    - ntcCd: A 공지사항(기본값) / C 게시판
    - 제목/내용/파일 입력
    """

    return NoticeInsService.insert_notice(
        db=db,
        chnl_cd=current_user["chnlCd"],
        login_usr_id=current_user["usrId"],
        payload=payload,
    )
