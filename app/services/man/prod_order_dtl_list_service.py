from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.man.prod_order_dtl_list_schema import (
    ProdOrderDtlListItem,
    ProdOrderDtlListResponse,
)


class ProdOrderDtlListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        sl_rlse_no: str,
        sl_rlse_seq: int,
    ) -> ProdOrderDtlListResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_ORDER_DTL_LIST
             @CHNL_CD      = ?
           , @SL_RLSE_NO   = ?
           , @SL_RLSE_SEQ  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, sl_rlse_no, sl_rlse_seq))
        rows = cur.fetchall()

        if not rows:
            return ProdOrderDtlListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ProdOrderDtlListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(ProdOrderDtlListItem(**normalized))

        return ProdOrderDtlListResponse(items=items, count=len(items))