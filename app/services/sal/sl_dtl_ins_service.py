# app/services/sal/sl_dtl_ins_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.sal.sl_dtl_ins_schema import (
    SlDtlInsData,
    SlDtlInsRequest,
    SlDtlInsResponse,
)


class SlDtlInsService:
    @staticmethod
    def insert_sl_dtl(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: SlDtlInsRequest,
    ) -> SlDtlInsResponse:
        sql = """
        EXEC dbo.SP_SAL_SL_DTL_INS
             @CHNL_CD        = ?
           , @SL_RLSE_NO     = ?
           , @SL_RLSE_SEQ    = ?
           , @SL_ITM_CD      = ?
           , @HS_ORD_NO      = ?
           , @SL_ITM_PRC_VAL = ?
           , @SL_ITM_QTY     = ?
           , @SL_ITM_RMK     = ?
           , @IN_REQ_DT      = ?   
           , @LOGIN_USR_ID   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(
            sql,
            (
                chnl_cd,
                payload.sl_rlse_no,
                payload.sl_rlse_seq,
                payload.sl_itm_cd,
                payload.hs_ord_no,
                payload.sl_itm_prc_val,
                payload.sl_itm_qty,
                payload.sl_itm_rmk,
                payload.in_req_dt,
                login_usr_id,
            ),
        )

        row = cur.fetchone()
        # INSERT지만 트랜잭션 반영 위해 commit 필요할 수 있음 (현재 구조가 raw_conn 커밋 기반이면 아래 실행)
        raw_conn.commit()

        if not row:
            return SlDtlInsResponse(
                rtnCd="ERR",
                rtnMsg="No response from procedure",
                data=None,
            )

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        rtn_cd = (data.get("RTN_CD") or "").strip()
        rtn_msg = (data.get("RTN_MSG") or "").strip()
        sl_rlse_seq = data.get("SL_RLSE_SEQ")

        return SlDtlInsResponse(
            rtnCd=rtn_cd or "ERR",
            rtnMsg=rtn_msg or "UNKNOWN",
            data=(
                SlDtlInsData(slRlseSeq=int(sl_rlse_seq))
                if rtn_cd == "OK" and sl_rlse_seq is not None
                else None
            ),
        )
