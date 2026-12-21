from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date
from app.schemas.sys.notice_schema import NoticeItem, NoticeListResponse


class NoticeService:

    @staticmethod
    def get_notice_list(
    *,
    db: Session,
    chnl_cd: str,
    ntc_cd: str,
    fm_dt: date | None,
    to_dt: date | None,
) -> NoticeListResponse:

        sql = text("""
                    EXEC dbo.SP_SYS_NTC_LIST
                        @CHNL_CD = :chnl_cd,
                        @NTC_CD  = :ntc_cd,
                        @FM_DT   = :fm_dt,
                        @TO_DT   = :to_dt
                """)

        rows = db.execute(sql, {
                                "chnl_cd": chnl_cd,
                                "ntc_cd": ntc_cd,
                                "fm_dt": fm_dt,
                                "to_dt": to_dt,
                            }).fetchall()

        data = [
                NoticeItem(
                    rn=row.RN,
                    ntcNo=row.NTC_NO,    
                    titDesc=row.TIT_DESC,
                    creDt=row.CRE_DT,
                )
                for row in rows
            ]

        return NoticeListResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=data,
        )
