# app/services/pur/pur_clz_close_cancel_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_clz_close_cancel_schema import PurClzCloseCancelReq, PurClzCloseCancelRes


class PurClzCloseCancelService:
    @staticmethod
    def cancel(*, db: Session, chnl_cd: str, req: PurClzCloseCancelReq) -> PurClzCloseCancelRes:
        sql = """
        EXEC dbo.SP_PUR_CLZ_CLOSE_CANCEL
             @CHNL_CD       = ?
           , @PUR_CLZ_YRMON = ?
           , @CO_NO         = ?
           , @AREA_CD       = ?
           , @ITM_CD        = ?
           , @SL_ADJ_CD     = ?
           , @INAUD_DT      = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(
                sql,
                (
                    chnl_cd,
                    req.pur_clz_yrmon,
                    req.co_no,
                    req.area_cd,
                    req.itm_cd,
                    req.sl_adj_cd,
                    req.inaud_dt,
                ),
            )
            row = cur.fetchone()
            db.commit()
        except Exception:
            db.rollback()
            raise

        if not row:
            return PurClzCloseCancelRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        return PurClzCloseCancelRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
        )
