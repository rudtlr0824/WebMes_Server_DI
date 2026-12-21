from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.qlt.qlt_jaju_insp_cd_schema import (
    QltJajuInspCdItem,
    QltJajuInspCdResponse,
)


class QltJajuInspCdService:

    @staticmethod
    def get_qlt_jaju_insp_cd_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
        insp_tp_cd: str,
    ) -> QltJajuInspCdResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_INSP_CD
                 @CHNL_CD    = :chnl_cd,
                 @ITM_CD     = :itm_cd,
                 @INSP_TP_CD = :insp_tp_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": itm_cd,
                "insp_tp_cd": insp_tp_cd,
            },
        ).mappings().all()

        data = [
            QltJajuInspCdItem(
                rn=row.get("RN"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                inspSeq=row.get("INSP_SEQ"),

                inspN1stClssNm=row.get("INSP_N1ST_CLSS_NM"),
                inspN2ndClssNm=row.get("INSP_N2ND_CLSS_NM"),
                inspN3rdClssNm=row.get("INSP_N3RD_CLSS_NM"),

                inspTpCd=row.get("INSP_TP_CD"),
                inspTpNm=row.get("INSP_TP_NM"),

                inspChrTrueVal=row.get("INSP_CHR_TRUE_VAL"),
                inspNoTolVal=row.get("INSP_NO_TOL_VAL"),
                inspMaxVal=row.get("INSP_MAX_VAL"),
                inspMinVal=row.get("INSP_MIN_VAL"),

                chnlCd=row.get("CHNL_CD"),
                inspOrdSeq=row.get("INSP_ORD_SEQ"),
                custItmCd=row.get("CUST_ITM_CD"),
                creUsrId=row.get("CRE_USR_ID"),
                updUsrId=row.get("UPD_USR_ID"),
            )
            for row in rows
        ]

        return QltJajuInspCdResponse(
            rtnCd="OK",
            rtnMsg="조회되었습니다.",
            data=data,
        )