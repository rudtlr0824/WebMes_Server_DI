# app/services/pur/pur_prc_mtrl_dtl_del_service.py
from __future__ import annotations

from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.schemas.pur.pur_prc_mtrl_dtl_del_schema import PurPrcMtrlDtlDelRes


class PurPrcMtrlDtlDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
        itm_bztp_flg: str,
        co_no: Optional[str],
        cng_aply_dt: Optional[date],
    ) -> PurPrcMtrlDtlDelRes:
        sql = """
        EXEC dbo.SP_PUR_PRC_MTRL_DTL_DELETE
             @CHNL_CD      = ?
           , @ITM_CD       = ?
           , @ITM_BZTP_FLG = ?
           , @CO_NO        = ?
           , @CNG_APLY_DT  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(sql, (chnl_cd, itm_cd, itm_bztp_flg, co_no, cng_aply_dt))
            row = cur.fetchone()
            db.commit()
        except Exception:
            db.rollback()
            raise

        if not row:
            return PurPrcMtrlDtlDelRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        return PurPrcMtrlDtlDelRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
        )
