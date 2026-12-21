from fastapi import APIRouter, Depends, File, Response, UploadFile, status, Query
from typing import Literal
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.notice_dtl_service import NoticeDtlService
from app.schemas.sys.notice_dtl_schema import NoticeDetailResponse
from app.schemas.sys.ntc_file_schema import NtcFileResponse
from app.services.sys.ntc_file_service import NtcFileService

router = APIRouter(
    prefix="/sys/notice",
    tags=["SYS - 공지사항"],
)


@router.post(
    "/{ntc_no}/file",
    response_model=NtcFileResponse,
    status_code=status.HTTP_200_OK,
    summary="공지사항 첨부파일 업로드/교체",
)
async def save_notice_file(
    ntc_no: int,
    ntcCd: Literal['A', 'C'] | None = Query(None, description='대상 게시글 구분 확인용. 생략 시 DB에서 확인'),
    file: UploadFile = File(..., description="업로드할 첨부파일"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await NtcFileService.save(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_cd=NoticeDtlService.resolve_notice_type(
            db=db, chnl_cd=current_user['chnlCd'], ntc_no=ntc_no, ntc_cd=ntcCd),
        ntc_no=ntc_no,
        upload_file=file,
        upd_usr_id=current_user["usrId"],
    )


@router.delete(
    "/{ntc_no}/file",
    response_model=NtcFileResponse,
    summary="공지사항 첨부파일 삭제",
)
def delete_notice_file(
    ntc_no: int,
    ntcCd: Literal['A', 'C'] | None = Query(None, description='대상 게시글 구분 확인용. 생략 시 DB에서 확인'),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return NtcFileService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_cd=NoticeDtlService.resolve_notice_type(
            db=db, chnl_cd=current_user['chnlCd'], ntc_no=ntc_no, ntc_cd=ntcCd),
        ntc_no=ntc_no,
        upd_usr_id=current_user["usrId"],
    )


@router.get(
    "/{ntc_no}/download",
    response_class=Response,
    responses={
        200: {"content": {"application/octet-stream": {}}},
        404: {"description": "게시글 또는 첨부파일 없음"},
    },
)
def download_notice_file(
    ntc_no: int,
    ntcCd: Literal['A', 'C'] | None = Query(None, description='대상 게시글 구분 확인용. 생략 시 DB에서 확인'),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return NoticeDtlService.download_notice_file(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
        ntc_cd=ntcCd,
    )


@router.get(
    "/{ntc_no}",
    response_model=NoticeDetailResponse
)
def get_notice_detail(
    ntc_no: int,
    ntcCd: Literal['A', 'C'] | None = Query(None, description='대상 게시글 구분 확인용. 생략 시 DB에서 확인'),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    공지사항 상세 조회
    - JWT 필수
    - PK(NTC_NO) 기준 조회
    """

    return NoticeDtlService.get_notice_detail(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
        ntc_cd=ntcCd,
    )
