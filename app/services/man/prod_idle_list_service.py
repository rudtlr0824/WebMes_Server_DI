from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.man.prod_idle_list_schema import (
    ProdIdleListItem,
    ProdIdleListResponse,
)


class ProdIdleListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        proc_lot_no: str,
    ) -> ProdIdleListResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_IDLE_LIST
             @CHNL_CD     = ?
           , @PROC_LOT_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, proc_lot_no))
        rows = cur.fetchall()

        if not rows:
            return ProdIdleListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ProdIdleListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(ProdIdleListItem(**normalized))

        return ProdIdleListResponse(items=items, count=len(items))
