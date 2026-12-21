# app/services/pur/pur_ord_dtl_upd_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_dtl_upd_schema import PurOrdDtlUpdReq, PurOrdDtlUpdRes


class PurOrdDtlUpdService:
    @staticmethod
    def update_pur_ord_dtl(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        pur_ord_no: str,
        pur_ord_seq: int,
        payload: PurOrdDtlUpdReq,
    ) -> PurOrdDtlUpdRes:
        sql = """
        EXEC dbo.SP_PUR_ORD_DTL_UPDATE
             @CHNL_CD     = ?
           , @PUR_ORD_NO  = ?
           , @PUR_ORD_SEQ = ?
           , @ITM_CD      = ?
           , @CO_UT_PRC   = ?
           , @PUR_QTY     = ?
           , @PUR_AMT     = ?
           , @PUR_ITM_RMK = ?
           , @DUE_DT      = ?
           , @UPD_USR_ID  = ?;
        """

        params = (
            chnl_cd,
            pur_ord_no,
            pur_ord_seq,
            payload.itm_cd,
            payload.co_ut_prc,
            payload.pur_qty,
            payload.pur_amt,
            payload.pur_itm_rmk,
            payload.due_dt,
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
            return PurOrdDtlUpdRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        return PurOrdDtlUpdRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
        )
