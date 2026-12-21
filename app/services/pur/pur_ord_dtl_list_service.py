# app/services/pur/pur_ord_dtl_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_dtl_list_schema import PurOrdDtlItem


class PurOrdDtlService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, pur_ord_no: str, pur_co_cd: str | None) -> list[PurOrdDtlItem]:
        sql = """
        EXEC dbo.SP_PUR_ORD_DTL_LIST
            @CHNL_CD    = ?
           , @PUR_ORD_NO = ?
           , @PUR_CO_CD  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, pur_ord_no, pur_co_cd))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]  # 대문자 컬럼명 기준
        items: list[PurOrdDtlItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}  # snake_case(소문자) 매핑
            items.append(PurOrdDtlItem(**normalized))

        return items
