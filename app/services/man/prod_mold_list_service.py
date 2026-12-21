from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.man.prod_mold_list_schema import (
    ProdMoldListItem,
    ProdMoldListResponse,
)


class ProdMoldListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        proc_lot_no: str,
    ) -> ProdMoldListResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_MOLD_LIST
             @CHNL_CD     = ?
           , @PROC_LOT_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, proc_lot_no))
        rows = cur.fetchall()

        if not rows:
            return ProdMoldListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ProdMoldListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(ProdMoldListItem(**normalized))

        return ProdMoldListResponse(items=items, count=len(items))
