# app/services/pur/pur_ord_dtl_del_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_dtl_del_schema import PurOrdDtlDelRes


class PurOrdDtlDelService:
    @staticmethod
    def delete_dtl(
        *,
        db: Session,
        chnl_cd: str,
        pur_ord_no: str,
        pur_ord_seq: int,
    ) -> PurOrdDtlDelRes:
        sql = "EXEC dbo.SP_PUR_ORD_DTL_DELETE ?, ?, ?;"

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(sql, (chnl_cd, pur_ord_no, pur_ord_seq))
            row = cur.fetchone()
            db.commit()
        except Exception:
            db.rollback()
            raise

        if not row:
            return PurOrdDtlDelRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]  # RTN_CD, RTN_MSG
        data = dict(zip(cols, row))

        return PurOrdDtlDelRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
        )
