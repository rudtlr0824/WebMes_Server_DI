from sqlalchemy.orm import Session
from sqlalchemy import text
from app.services.sys.notice_dtl_service import NoticeDtlService

from app.schemas.sys.notice_del_schema import NoticeDeleteResponse


class NoticeDelService:
    """
    공지사항 삭제 Service
    """

    @staticmethod
    def delete_notice(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
        ntc_cd: str | None = None,
    ) -> NoticeDeleteResponse:

        ntc_cd = NoticeDtlService.resolve_notice_type(
            db=db, chnl_cd=chnl_cd, ntc_no=ntc_no, ntc_cd=ntc_cd)
        sql = text("""
            EXEC dbo.SP_SYS_NTC_DELETE
                 @CHNL_CD = :chnl_cd,
                 @NTC_NO  = :ntc_no,
                 @NTC_CD  = :ntc_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ntc_no": ntc_no,
                "ntc_cd": ntc_cd,
            }
        )

        row = result.fetchone()
        db.commit()

        # 삭제된 건이 없는 경우
        if not row or row.AFFECTED_ROWS == 0:
            return NoticeDeleteResponse(
                rtnCd="NO_DATA",
                rtnMsg="삭제할 공지사항이 없습니다.",
            )

        return NoticeDeleteResponse(
            rtnCd="OK",
            rtnMsg="공지사항이 삭제되었습니다.",
        )
