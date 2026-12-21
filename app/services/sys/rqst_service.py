from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date
from app.schemas.sys.rqst_schema import RqstItem, RqstListResponse


class RqstService:

    @staticmethod
    def get_rqst_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> RqstListResponse:

        sql = text("""
            EXEC dbo.SP_SYS_RQST_LIST
                 @CHNL_CD = :chnl_cd,
                 @NTC_CD  = 'B',
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt,
                "to_dt": to_dt,
            }
        ).fetchall()

        data = [
            RqstItem(
                rn=row.RN,
                ntcStsCd=row.NTC_STS_CD,
                ntcStsNm=row.NTC_STS_NM,
                ntcNo=row.NTC_NO,
                titDesc=row.TIT_DESC,
                creDt=row.CRE_DT,
            )
            for row in rows
        ]

        return RqstListResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=data,
        )
