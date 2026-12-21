from fastapi import APIRouter, Depends, Query, HTTPException, Request
from typing import Literal
from sqlalchemy.orm import Session
from datetime import date
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.notice_service import NoticeService
from app.schemas.sys.notice_schema import NoticeListResponse

router = APIRouter(
    prefix="/sys/notice",
    tags=["SYS - 공지사항"],
)


@router.get("", response_model=NoticeListResponse)
def get_notice_list(
    request: Request,
    ntcCd: Literal['A', 'C'] = Query('A', description='게시글 구분: A 공지사항 / C 게시판', examples=['C']),
    ntc_cd: Literal['A', 'C'] | None = Query(None, deprecated=True, description='기존 호출 호환용. ntcCd 사용 권장'),
    fm_dt: date | None = Query(None, description='시작일(포함). 생략하면 시작 제한 없음'),
    to_dt: date | None = Query(None, description='종료일(포함). 생략하면 종료 제한 없음. 양쪽 생략 시 전체 기간'),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    공지사항 목록 조회
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    if ntc_cd is not None and 'ntcCd' in request.query_params and ntcCd != ntc_cd:
        raise HTTPException(status_code=422, detail='ntcCd와 ntc_cd가 일치하지 않습니다.')
    if fm_dt is not None and to_dt is not None and fm_dt > to_dt:
        raise HTTPException(status_code=422, detail='시작일은 종료일보다 늦을 수 없습니다.')
    return NoticeService.get_notice_list(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_cd=ntc_cd if ntc_cd is not None else ntcCd,
        fm_dt=fm_dt,
        to_dt=to_dt,
    )
