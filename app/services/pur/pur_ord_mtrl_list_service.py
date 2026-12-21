# app/services/pur/pur_ord_mtrl_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_mtrl_list_schema import PurOrdMtrlItem


class PurOrdMtrlService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, sl_rlse_no: str, co_no: str) -> list[PurOrdMtrlItem]:
        sql = """
        EXEC dbo.SP_PUR_ORD_MTRL_LIST
             @CHNL_CD    = ?
           , @SL_RLSE_NO = ?
           , @CO_NO      = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, sl_rlse_no, co_no))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[PurOrdMtrlItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PurOrdMtrlItem(**normalized))

        return items
