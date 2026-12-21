import re

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sys.ntc_file_schema import NtcFileResponse
from app.services.sys.ntc_file_download_service import NtcFileDownloadService


class NtcFileService:
    """공지사항/개발요청사항 단일 첨부파일 공통 Service."""

    NTC_SEQ = 1
    MAX_FILE_NAME_LENGTH = 500

    @staticmethod
    async def save(
        *,
        db: Session,
        chnl_cd: str,
        ntc_cd: str,
        ntc_no: int,
        upload_file: UploadFile,
        upd_usr_id: str,
    ) -> NtcFileResponse:
        file_name = NtcFileService._normalize_file_name(upload_file.filename)
        file_data = await upload_file.read()
        if not file_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="빈 파일은 업로드할 수 없습니다.",
            )

        try:
            row = db.execute(
                text("""
                    EXEC dbo.SP_SYS_NTC_FILE_UPDATE
                         @CHNL_CD     = :chnl_cd,
                         @NTC_CD      = :ntc_cd,
                         @NTC_NO      = :ntc_no,
                         @NTC_SEQ     = :ntc_seq,
                         @FILE_NM     = :file_nm,
                         @NTC_FILE    = :ntc_file,
                         @UPD_USR_ID  = :upd_usr_id
                """),
                {
                    "chnl_cd": chnl_cd,
                    "ntc_cd": ntc_cd,
                    "ntc_no": ntc_no,
                    "ntc_seq": NtcFileService.NTC_SEQ,
                    "file_nm": file_name,
                    "ntc_file": file_data,
                    "upd_usr_id": upd_usr_id,
                },
            ).fetchone()

            if not row or row.AFFECTED_ROWS == 0:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="게시글을 찾을 수 없습니다.",
                )

            db.commit()
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

        return NtcFileResponse(
            rtnCd="OK",
            rtnMsg="첨부파일이 저장되었습니다.",
        )

    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        ntc_cd: str,
        ntc_no: int,
        upd_usr_id: str,
    ) -> NtcFileResponse:
        try:
            row = db.execute(
                text("""
                    EXEC dbo.SP_SYS_NTC_FILE_DELETE
                         @CHNL_CD     = :chnl_cd,
                         @NTC_CD      = :ntc_cd,
                         @NTC_NO      = :ntc_no,
                         @NTC_SEQ     = :ntc_seq,
                         @UPD_USR_ID  = :upd_usr_id
                """),
                {
                    "chnl_cd": chnl_cd,
                    "ntc_cd": ntc_cd,
                    "ntc_no": ntc_no,
                    "ntc_seq": NtcFileService.NTC_SEQ,
                    "upd_usr_id": upd_usr_id,
                },
            ).fetchone()

            if not row or row.AFFECTED_ROWS == 0:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="삭제할 첨부파일을 찾을 수 없습니다.",
                )

            db.commit()
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            raise

        return NtcFileResponse(
            rtnCd="OK",
            rtnMsg="첨부파일이 삭제되었습니다.",
        )

    @staticmethod
    def download(
        *,
        db: Session,
        chnl_cd: str,
        ntc_cd: str,
        ntc_no: int,
    ):
        return NtcFileDownloadService.download(
            db=db,
            chnl_cd=chnl_cd,
            ntc_cd=ntc_cd,
            ntc_no=ntc_no,
            ntc_seq=NtcFileService.NTC_SEQ,
        )

    @staticmethod
    def _normalize_file_name(file_name: str | None) -> str:
        name = re.split(r"[\\/]", file_name or "")[-1]
        name = "".join(
            character
            for character in name
            if ord(character) >= 32 and ord(character) != 127
        ).strip(" .")

        if not name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="유효한 파일명이 필요합니다.",
            )
        if len(name) > NtcFileService.MAX_FILE_NAME_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "파일명은 "
                    f"{NtcFileService.MAX_FILE_NAME_LENGTH}자를 초과할 수 없습니다."
                ),
            )
        return name
