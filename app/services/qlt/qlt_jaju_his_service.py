from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date

from app.schemas.qlt.qlt_jaju_his_schema import (
    QltJajuHisItem,
    QltJajuHisResponse,
)


class QltJajuHisService:

    @staticmethod
    def get_qlt_jaju_his_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
    ) -> QltJajuHisResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_HIS
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt,
                 @TO_DT   = :to_dt
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.strftime("%Y-%m-%d"),
                "to_dt": to_dt.strftime("%Y-%m-%d"),
            },
        ).mappings().all()

        data = [
            QltJajuHisItem(
                routNm=row.get("ROUT_NM"),
                itmGrpNm=row.get("ITM_GRP_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),

                aFlg=row.get("A_FLG"),
                bFlg=row.get("B_FLG"),
                cFlg=row.get("C_FLG"),
                zFlg=row.get("Z_FLG"),

                inspUsrId=row.get("INSP_USR_ID"),
                inspUsrNm=row.get("INSP_USR_NM"),
                inspDt=row.get("INSP_DT"),

                inspStsNm=row.get("INSP_STS_NM"),
                inspStsA=row.get("INSP_STS_A"),
                inspStsB=row.get("INSP_STS_B"),
                inspStsC=row.get("INSP_STS_C"),
                inspStsZ=row.get("INSP_STS_Z"),

                gbn=row.get("GBN"),
                chnlCd=row.get("CHNL_CD"),
                custItmCd=row.get("CUST_ITM_CD"),
                inspWrkCd=row.get("INSP_WRK_CD"),
                
                nextGbn=row.get("NEXT_GBN"),
                nextGbnNm=row.get("NEXT_GBN_NM"),
            )
            for row in rows
        ]

        return QltJajuHisResponse(
            rtnCd="OK",
            rtnMsg="조회되었습니다.",
            data=data,
        )