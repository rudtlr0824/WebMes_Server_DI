from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.sal.sl_dtl_del_schema import SlDtlDelResponse


class SlDtlDelService:
    @staticmethod
    def delete_dtl(
        *,
        db: Session,
        chnl_cd: str,
        sl_rlse_no: str,
        sl_rlse_seq: int,
    ) -> SlDtlDelResponse:
        sql = """
        EXEC dbo.SP_SAL_SL_DTL_DEL
           @CHNL_CD     = ?
         , @SL_RLSE_NO   = ?
         , @SL_RLSE_SEQ  = ?
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, sl_rlse_no, sl_rlse_seq))
        row = cur.fetchone()

        # ✅ 반영 안되는 문제 방지
        raw_conn.commit()

        if row:
            cols = [desc[0] for desc in cur.description]
            data = dict(zip(cols, row))
            rtn_cd = (data.get("RTN_CD") or "").strip()
            rtn_msg = (data.get("RTN_MSG") or "").strip()
            return SlDtlDelResponse(rtnCd=rtn_cd or "OK", rtnMsg=rtn_msg or "SUCCESS")

        return SlDtlDelResponse(rtnCd="OK", rtnMsg="SUCCESS")