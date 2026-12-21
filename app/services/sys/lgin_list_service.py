from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date
from app.schemas.sys.lgin_list_schema import (
    LginListItem,
    LginListResponse,
)


class LginListService:

    @staticmethod
    def get_lgin_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> LginListResponse:

        sql = text("""
            EXEC dbo.SP_SYS_LGIN_LIST
                 @CHNL_CD = :chnl_cd,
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
            LginListItem(
                pgmClssCd=row.PGM_CLSS_CD,
                pgmClssNm=row.PGM_CLSS_NM,
                lginUsrNm=row.LGIN_USR_NM,
                lginUsrId=row.LGIN_USR_ID,
                lginStDt=row.LGIN_ST_DT,
                lginEndDt=row.LGIN_END_DT,
                lginMm=row.LGIN_MM,
            )
            for row in rows
        ]

        return LginListResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=data,
        )
