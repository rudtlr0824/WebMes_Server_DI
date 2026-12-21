# app/services/pur/pur_ord_dtl_ins_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_dtl_ins_schema import PurOrdDtlInsReq, PurOrdDtlInsRes


class PurOrdDtlInsService:
    @staticmethod
    def insert_pur_ord_dtl(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: PurOrdDtlInsReq,
    ) -> PurOrdDtlInsRes:
        sql = """
        EXEC dbo.SP_PUR_ORD_DTL_INSERT
             @CHNL_CD     = ?
           , @PUR_ORD_NO  = ?
           , @ITM_CD      = ?
           , @CO_UT_PRC   = ?
           , @PUR_QTY     = ?
           , @PUR_AMT     = ?
           , @PUR_ITM_RMK = ?
           , @SL_ORD_NO   = ?
           , @DUE_DT      = ?
           , @CRE_USR_ID  = ?
           , @UPD_USR_ID  = ?;
        """

        params = (
            chnl_cd,
            payload.pur_ord_no,
            payload.itm_cd,
            payload.co_ut_prc,
            payload.pur_qty,
            payload.pur_amt,
            payload.pur_itm_rmk,
            payload.sl_ord_no,
            payload.due_dt,
            login_usr_id,
            login_usr_id,
        )

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(sql, params)
            row = cur.fetchone()
            db.commit()
        except Exception:
            db.rollback()
            raise

        if not row:
            return PurOrdDtlInsRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        return PurOrdDtlInsRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
            pur_ord_seq=data.get("PUR_ORD_SEQ"),
        )
