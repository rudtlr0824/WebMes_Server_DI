from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.qlt.qlt_jaju_insp_upd_schema import (
    QltJajuInspUpdRequest,
    QltJajuInspUpdResponse,
)


class QltJajuInspUpdService:

    @staticmethod
    def update_qlt_jaju_insp(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: QltJajuInspUpdRequest,
    ) -> QltJajuInspUpdResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_INSP_UPDATE
                 @ITM_CD            = :itm_cd,
                 @INSP_SEQ          = :insp_seq,
                 @INSP_N1ST_CLSS_NM = :insp_n1st_clss_nm,
                 @INSP_N2ND_CLSS_NM = :insp_n2nd_clss_nm,
                 @INSP_N3RD_CLSS_NM = :insp_n3rd_clss_nm,
                 @INSP_TP_CD        = :insp_tp_cd,
                 @INSP_CHR_TRUE_VAL = :insp_chr_true_val,
                 @INSP_MIN_VAL      = :insp_min_val,
                 @INSP_MAX_VAL      = :insp_max_val,
                 @INSP_NO_TOL_VAL   = :insp_no_tol_val,
                 @UPD_USR_ID        = :upd_usr_id,
                 @CHNL_CD           = :chnl_cd,
                 @INSP_ORD_SEQ      = :insp_ord_seq,
                 @CUST_ITM_CD       = :cust_itm_cd
        """)

        row = db.execute(
            sql,
            {
                "itm_cd": req.itmCd,
                "insp_seq": req.inspSeq,
                "insp_n1st_clss_nm": req.inspN1stClssNm,
                "insp_n2nd_clss_nm": req.inspN2ndClssNm,
                "insp_n3rd_clss_nm": req.inspN3rdClssNm,
                "insp_tp_cd": req.inspTpCd,
                "insp_chr_true_val": req.inspChrTrueVal,
                "insp_min_val": req.inspMinVal,
                "insp_max_val": req.inspMaxVal,
                "insp_no_tol_val": req.inspNoTolVal,
                "upd_usr_id": usr_id,
                "chnl_cd": chnl_cd,
                "insp_ord_seq": req.inspOrdSeq,
                "cust_itm_cd": req.custItmCd,
            },
        ).mappings().first()

        db.commit()

        return QltJajuInspUpdResponse(
            rtnCd=row.get("RTN_CD", "OK") if row else "OK",
            rtnMsg=row.get("RTN_MSG", "수정되었습니다.") if row else "수정되었습니다.",
            rowCount=row.get("ROW_COUNT", 0) if row else 0,
        )