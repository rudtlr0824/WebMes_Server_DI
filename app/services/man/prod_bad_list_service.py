from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.man.prod_bad_list_schema import (
    ProdBadListItem,
    ProdBadListResponse,
)


class ProdBadListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        proc_lot_no: str,
    ) -> ProdBadListResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_BAD_LIST
             @CHNL_CD     = ?
           , @PROC_LOT_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, proc_lot_no))
        rows = cur.fetchall()

        if not rows:
            return ProdBadListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ProdBadListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(ProdBadListItem(**normalized))

        return ProdBadListResponse(items=items, count=len(items))
