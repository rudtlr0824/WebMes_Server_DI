from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.sal.sl_dtl_upd_schema import SlDtlUpdRequest, SlDtlUpdResponse


class SlDtlUpdService:
    @staticmethod
    def update_dtl(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        sl_rlse_no: str,
        sl_rlse_seq: int,
        payload: SlDtlUpdRequest,
    ) -> SlDtlUpdResponse:
        sql = """
        EXEC dbo.SP_SAL_SL_DTL_UPD
           @CHNL_CD        = ?
         , @SL_RLSE_NO      = ?
         , @SL_RLSE_SEQ     = ?
         , @SL_ITM_CD       = ?
         , @SL_ITM_QTY      = ?
         , @SL_ITM_PRC_VAL  = ?
         , @SL_ITM_AMT      = ?
         , @SL_ITM_RMK      = ?
         , @IN_REQ_DT       = ?
         , @UPD_USR_ID      = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(
            sql,
            (
                chnl_cd,
                sl_rlse_no,
                sl_rlse_seq,
                payload.sl_itm_cd,
                payload.sl_itm_qty,
                payload.sl_itm_prc_val,
                payload.sl_itm_amt,
                payload.sl_itm_rmk,
                payload.in_req_dt,
                login_usr_id,
            ),
        )

        row = cur.fetchone()
        # ✅ pyodbc로 직접 커서 사용 시 commit 필요할 수 있음(너가 물어본 부분)
        raw_conn.commit()

        if row:
            cols = [desc[0] for desc in cur.description]
            data = dict(zip(cols, row))
            rtn_cd = (data.get("RTN_CD") or "").strip()
            rtn_msg = (data.get("RTN_MSG") or "").strip()
            return SlDtlUpdResponse(rtnCd=rtn_cd or "OK", rtnMsg=rtn_msg or "SUCCESS")

        return SlDtlUpdResponse(rtnCd="OK", rtnMsg="SUCCESS")