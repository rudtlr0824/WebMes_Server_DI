# app/services/pur/pur_ord_mst_sub_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_mst_sub_schema import PurOrdMstSubItem


class PurOrdMstSubService:
    @staticmethod
    def get_item(*, db: Session, chnl_cd: str, pur_ord_no: str) -> PurOrdMstSubItem | None:
        sql = """
        EXEC dbo.SP_PUR_ORD_MST_SUB_LIST
             @CHNL_CD    = ?
           , @PUR_ORD_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, pur_ord_no))
        row = cur.fetchone()

        if not row:
            return None

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))
        normalized = {k.lower(): v for k, v in data.items()}

        return PurOrdMstSubItem(**normalized)
