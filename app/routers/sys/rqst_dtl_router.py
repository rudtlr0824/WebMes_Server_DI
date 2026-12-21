from fastapi import APIRouter, Depends, File, Response, UploadFile, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.services.sys.rqst_dtl_service import RqstDetailService
from app.schemas.sys.rqst_dtl_schema import RqstDetailResponse
from app.schemas.sys.ntc_file_schema import NtcFileResponse
from app.services.sys.ntc_file_service import NtcFileService

router = APIRouter(
    prefix="/sys/request",
    tags=["SYS - 개발요청사항"],
)


@router.post(
    "/{ntc_no}/file",
    response_model=NtcFileResponse,
    status_code=status.HTTP_200_OK,
    summary="개발요청사항 첨부파일 업로드/교체",
)
async def save_rqst_file(
    ntc_no: int,
    file: UploadFile = File(..., description="업로드할 첨부파일"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await NtcFileService.save(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_cd="B",
        ntc_no=ntc_no,
        upload_file=file,
        upd_usr_id=current_user["usrId"],
    )


@router.delete(
    "/{ntc_no}/file",
    response_model=NtcFileResponse,
    summary="개발요청사항 첨부파일 삭제",
)
def delete_rqst_file(
    ntc_no: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return NtcFileService.delete(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_cd="B",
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
def download_rqst_file(
    ntc_no: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return RqstDetailService.download_rqst_file(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
    )


@router.get("/{ntc_no}", response_model=RqstDetailResponse)
def get_rqst_detail(
    ntc_no: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    개발요청사항 상세 조회
    - JWT 필수
    - 채널코드: 토큰에서 추출
    """

    return RqstDetailService.get_rqst_detail(
        db=db,
        chnl_cd=current_user["chnlCd"],
        ntc_no=ntc_no,
    )
