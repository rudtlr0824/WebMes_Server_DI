from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.sal.sl_mst_del_schema import SlMstDelResponse


class SlMstDelService:
    @staticmethod
    def delete_sl_mst(
        *,
        db: Session,
        chnl_cd: str,
        sl_rlse_no: str,
    ) -> SlMstDelResponse:
        sql = "EXEC dbo.SP_SAL_SL_MST_DEL ?, ?;"

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(sql, (chnl_cd, sl_rlse_no))
            row = cur.fetchone()
            db.commit()
        except Exception:
            db.rollback()
            raise

        if not row:
            return SlMstDelResponse(rtnCd="ERR", rtnMsg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]  # RTN_CD, RTN_MSG
        data = dict(zip(cols, row))

        return SlMstDelResponse(
            rtnCd=(data.get("RTN_CD") or "").strip(),
            rtnMsg=(data.get("RTN_MSG") or "").strip(),
        )