from datetime import date
from typing import Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_jaju_work_list_schema import (
    QltJajuWorkListItem,
    QltJajuWorkListResponse,
)


class QltJajuWorkListService:

    @staticmethod
    def get_qlt_jaju_work_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: date,
        to_dt: date,
        barcd_val: Optional[str] = None,
        rout_cd: Optional[str] = None,
    ) -> QltJajuWorkListResponse:
        sql = text("""
            EXEC dbo.SP_QLT_JAJU_WORK_LIST
                 @CHNL_CD     = :chnl_cd,
                 @FM_DT       = :fm_dt,
                 @TO_DT       = :to_dt,
                 @PROD_ORD_NO = :barcd_val,
                 @ROUT_CD     = :rout_cd
        """)
        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt.strftime("%Y-%m-%d"),
                "to_dt": to_dt.strftime("%Y-%m-%d"),
                "barcd_val": barcd_val,
                "rout_cd": rout_cd,
            },
        ).mappings().all()

        data = [
            QltJajuWorkListItem(
                rn=row.get("RN"),
                chnlCd=row.get("CHNL_CD"),
                prodOrdNo=row.get("PROD_ORD_NO"),
                prodOrdSeq=row.get("PROD_ORD_SEQ"),
                procLotNo=row.get("PROC_LOT_NO"),
                routItmCd=row.get("ROUT_ITM_CD"),
                routCd=row.get("ROUT_CD"),
                routNm=row.get("ROUT_NM"),
                routSeq=row.get("ROUT_SEQ"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                custItmCd=row.get("CUST_ITM_CD"),
                makeDt=row.get("MAKE_DT"),
                makeEndDt=row.get("MAKE_END_DT"),
                makeUsrId=row.get("MAKE_USR_ID"),
                makeUsrNm=row.get("MAKE_USR_NM"),
                locCd=row.get("LOC_CD"),
                locNm=row.get("LOC_NM"),
                itmQty=row.get("ITM_QTY"),
                eqNo=row.get("EQ_NO"),
                eqNm=row.get("EQ_NM"),
                clzFlg=row.get("CLZ_FLG"),
                inspStsA=row.get("INSP_STS_A"),
                inspStsB=row.get("INSP_STS_B"),
                inspStsC=row.get("INSP_STS_C"),
                inspStsZ=row.get("INSP_STS_Z"),
                inspStsNm=row.get("INSP_STS_NM"),
                nextGbn=row.get("NEXT_GBN"),
                nextGbnNm=row.get("NEXT_GBN_NM"),
                aKnt=row.get("A_KNT"),
                bKnt=row.get("B_KNT"),
                cKnt=row.get("C_KNT"),
                zKnt=row.get("Z_KNT"),
            )
            for row in rows
        ]
        return QltJajuWorkListResponse(
            rtnCd="OK",
            rtnMsg="조회되었습니다.",
            data=data,
        )
