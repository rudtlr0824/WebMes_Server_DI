from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.qlt.qlt_jaju_upd_schema import (
    QltJajuUpdRequest,
    QltJajuUpdResponse,
)


class QltJajuUpdService:

    @staticmethod
    def update_qlt_jaju(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: QltJajuUpdRequest,
    ) -> QltJajuUpdResponse:

        sql = text("""
            EXEC dbo.SP_QLT_JAJU_UPDATE
                 @ITM_CD          = :itm_cd,
                 @INSP_SEQ        = :insp_seq,
                 @GBN             = :gbn,
                 @INSP_DT         = :insp_dt,
                 @UPD_USR_ID      = :upd_usr_id,

                 @INSP_SELF_VAL   = :insp_self_val,
                 @INSP_SELF_VAL_2 = :insp_self_val_2,
                 @INSP_SELF_VAL_3 = :insp_self_val_3,
                 @INSP_SELF_VAL_4 = :insp_self_val_4,
                 @INSP_SELF_VAL_5 = :insp_self_val_5,

                 @OK_FLG          = :ok_flg,
                 @OK_FLG_2        = :ok_flg_2,
                 @OK_FLG_3        = :ok_flg_3,
                 @OK_FLG_4        = :ok_flg_4,
                 @OK_FLG_5        = :ok_flg_5,

                 @CFM_FLG         = :cfm_flg,
                 @CFM_FLG_2       = :cfm_flg_2,
                 @CFM_FLG_3       = :cfm_flg_3,
                 @CFM_FLG_4       = :cfm_flg_4,
                 @CFM_FLG_5       = :cfm_flg_5,

                 @INSP_SELF_DT    = :insp_self_dt,
                 @CHNL_CD         = :chnl_cd,
                 @CUST_ITM_CD     = :cust_itm_cd
        """)

        row = db.execute(
            sql,
            {
                "itm_cd": req.itmCd,
                "insp_seq": req.inspSeq,
                "gbn": req.gbn,
                "insp_dt": req.inspDt.strftime("%Y-%m-%d"),
                "upd_usr_id": usr_id,

                "insp_self_val": req.inspSelfVal,
                "insp_self_val_2": req.inspSelfVal2,
                "insp_self_val_3": req.inspSelfVal3,
                "insp_self_val_4": req.inspSelfVal4,
                "insp_self_val_5": req.inspSelfVal5,

                "ok_flg": req.okFlg,
                "ok_flg_2": req.okFlg2,
                "ok_flg_3": req.okFlg3,
                "ok_flg_4": req.okFlg4,
                "ok_flg_5": req.okFlg5,

                "cfm_flg": req.cfmFlg,
                "cfm_flg_2": req.cfmFlg2,
                "cfm_flg_3": req.cfmFlg3,
                "cfm_flg_4": req.cfmFlg4,
                "cfm_flg_5": req.cfmFlg5,

                "insp_self_dt": req.inspSelfDt.strftime("%Y-%m-%d"),
                "chnl_cd": chnl_cd,
                "cust_itm_cd": req.custItmCd,
            },
        ).mappings().first()

        db.commit()

        return QltJajuUpdResponse(
            rtnCd=row.get("RTN_CD", "OK") if row else "OK",
            rtnMsg=row.get("RTN_MSG", "수정되었습니다.") if row else "수정되었습니다.",
            rowCount=row.get("ROW_COUNT", 0) if row else 0,
        )