from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
import base64
import binascii

from app.schemas.sys.notice_ins_schema import (
    NoticeInsertData,
    NoticeInsertRequest,
    NoticeInsertResponse,
)


def decode_base64_safe(value: str | None):
    if not value:
        return None

    try:
        # data:...;base64, 접두사 제거
        if "," in value:
            value = value.split(",")[1]

        # padding 자동 보정
        missing_padding = len(value) % 4
        if missing_padding:
            value += "=" * (4 - missing_padding)

        return base64.b64decode(value)

    except (binascii.Error, ValueError):
        raise HTTPException(
            status_code=400,
            detail="첨부파일(Base64) 형식이 올바르지 않습니다.",
        )


class NoticeInsService:
    """
    공지사항 등록 Service
    """

    @staticmethod
    def insert_notice(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: NoticeInsertRequest,
    ) -> NoticeInsertResponse:

        # ✅ Base64 → bytes 변환 (접두사/패딩/잘못된 형식 방어)
        ntc_file_bytes = decode_base64_safe(payload.ntc_File)


        sql = text("""
            EXEC dbo.SP_SYS_NTC_INSERT
                 @CHNL_CD      = :chnl_cd,
                 @NTC_CD       = :ntc_cd,
                 @TIT_DESC     = :tit_desc,
                 @SUBJ_DESC    = :subj_desc,
                 @FILE_NM      = :file_nm,
                 @NTC_FILE     = :ntc_file,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ntc_cd": payload.ntcCd,
                "tit_desc": payload.titDesc,
                "subj_desc": payload.subjDesc,
                "file_nm": payload.file_Nm,
                "ntc_file": ntc_file_bytes,   # ⭐ bytes
                "login_usr_id": login_usr_id,
            }
        )

        row = result.fetchone()
        db.commit()

        return NoticeInsertResponse(
            data=NoticeInsertData(ntcNo=row.NTC_NO),
            rtnCd="OK",
            rtnMsg="공지사항이 등록되었습니다.",
        )
