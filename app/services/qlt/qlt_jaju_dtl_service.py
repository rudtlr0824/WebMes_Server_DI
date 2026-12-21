from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date
import base64

from app.schemas.qlt.qlt_jaju_dtl_schema import (
    QltJajuDtlItem,
    QltJajuDtlResponse,
)


def to_base64(value):
    if isinstance(value, (bytes, bytearray, memoryview)):
        return base64.b64encode(value).decode("utf-8")
    return value


class QltJajuDtlService:

    @staticmethod
    def get_qlt_jaju_dtl_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
        insp_self_clss_cd: str,
        insp_self_dt: date,
        insp_tp_cd: str,
    ) -> QltJajuDtlResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_DTL
                 @CHNL_CD           = :chnl_cd,
                 @ITM_CD            = :itm_cd,
                 @INSP_SELF_CLSS_CD = :insp_self_clss_cd,
                 @INSP_SELF_DT      = :insp_self_dt,
                 @INSP_TP_CD        = :insp_tp_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "itm_cd": itm_cd,
                "insp_self_clss_cd": insp_self_clss_cd,
                "insp_self_dt": insp_self_dt.strftime("%Y-%m-%d"),
                "insp_tp_cd": insp_tp_cd,
            },
        ).mappings().all()

        data = [
            QltJajuDtlItem(
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmGrpNm=row.get("ITM_GRP_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                inspItmImg=to_base64(row.get("INSP_ITM_IMG")),

                inspN1stClssNm=row.get("INSP_N1ST_CLSS_NM"),
                inspN2ndClssNm=row.get("INSP_N2ND_CLSS_NM"),
                inspN3rdClssNm=row.get("INSP_N3RD_CLSS_NM"),
                inspN4thClssNm=row.get("INSP_N4TH_CLSS_NM"),

                inspTpCd=row.get("INSP_TP_CD"),
                inspTpNm=row.get("INSP_TP_NM"),
                inspNoSgnCd=row.get("INSP_NO_SGN_CD"),
                inspChrTrueVal=row.get("INSP_CHR_TRUE_VAL"),
                inspNoTolVal=row.get("INSP_NO_TOL_VAL"),
                inspMaxVal=row.get("INSP_MAX_VAL"),
                inspMinVal=row.get("INSP_MIN_VAL"),

                inspSelfVal=row.get("INSP_SELF_VAL"),
                inspSelfVal2=row.get("INSP_SELF_VAL_2"),
                inspSelfVal3=row.get("INSP_SELF_VAL_3"),
                inspSelfVal4=row.get("INSP_SELF_VAL_4"),
                inspSelfVal5=row.get("INSP_SELF_VAL_5"),

                okFlg=row.get("OK_FLG") or "",
                okFlg2=row.get("OK_FLG_2") or "",
                okFlg3=row.get("OK_FLG_3") or "",
                okFlg4=row.get("OK_FLG_4") or "",
                okFlg5=row.get("OK_FLG_5") or "",

                cfmFlg=row.get("CFM_FLG") or "N",
                cfmFlg2=row.get("CFM_FLG_2") or "N",
                cfmFlg3=row.get("CFM_FLG_3") or "N",
                cfmFlg4=row.get("CFM_FLG_4") or "N",
                cfmFlg5=row.get("CFM_FLG_5") or "N",

                inspSeq=row.get("INSP_SEQ"),
                custItmCd=row.get("CUST_ITM_CD"),
                inspOrdSeq=row.get("INSP_ORD_SEQ"),

                itmPlsteFile=to_base64(row.get("ITM_PLSTE_FILE")),
                itmStdFile=to_base64(row.get("ITM_STD_FILE")),
                inspSelfDt=row.get("INSP_SELF_DT"),
                inspHisFlg=row.get("INSP_HIS_FLG"),
            )
            for row in rows
        ]

        return QltJajuDtlResponse(
            rtnCd="OK",
            rtnMsg="조회되었습니다.",
            data=data,
        )
