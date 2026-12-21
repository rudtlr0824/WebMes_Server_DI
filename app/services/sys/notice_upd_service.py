from sqlalchemy.orm import Session
from sqlalchemy import text
from app.services.sys.notice_dtl_service import NoticeDtlService

from app.schemas.sys.notice_upd_schema import (
    NoticeUpdateRequest,
    NoticeUpdateResponse,
)


class NoticeUpdService:
    """
    공지사항 수정 Service
    """

    @staticmethod
    def update_notice(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
        upd_usr_id: str,
        payload: NoticeUpdateRequest,
    ) -> NoticeUpdateResponse:

        ntc_cd = NoticeDtlService.resolve_notice_type(
            db=db, chnl_cd=chnl_cd, ntc_no=ntc_no, ntc_cd=payload.ntcCd)
        sql = text("""
            EXEC dbo.SP_SYS_NTC_UPDATE
                 @CHNL_CD     = :chnl_cd,
                 @NTC_NO      = :ntc_no,
                 @TIT_DESC    = :tit_desc,
                 @SUBJ_DESC   = :subj_desc,
                 @UPD_USR_ID  = :upd_usr_id,
                 @NTC_CD      = :ntc_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ntc_no": ntc_no,
                "ntc_cd": ntc_cd,
                "tit_desc": payload.titDesc,
                "subj_desc": payload.subjDesc,
                "upd_usr_id": upd_usr_id,
            }
        )

        row = result.fetchone()
        db.commit()
        if not row or row.AFFECTED_ROWS == 0:
            return NoticeUpdateResponse(rtnCd='NO_DATA', rtnMsg='수정할 공지사항이 없습니다.')

        return NoticeUpdateResponse(
            rtnCd="OK",
            rtnMsg="공지사항이 수정되었습니다.",
        )
