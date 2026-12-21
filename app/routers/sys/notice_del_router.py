from fastapi import APIRouter, Depends, Query
from typing import Literal
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.notice_del_service import NoticeDelService
from app.schemas.sys.notice_del_schema import NoticeDeleteResponse

router = APIRouter(
    prefix="/sys/notice",
    tags=["SYS - 공지사항"],
)


@router.delete(
    "/{ntc_no}",
    response_model=NoticeDeleteResponse
)
def delete_notice(
    ntc_no: int,
    ntcCd: Literal['A', 'C'] | None = Query(None, description='대상 게시글 구분 확인용. 생략 시 DB에서 확인'),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    공지사항 삭제
    - JWT 필수
    - PK(NTC_NO) 기준 삭제
    """

    return NoticeDelService.delete_notice(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
        ntc_cd=ntcCd,
    )
