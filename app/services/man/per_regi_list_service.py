from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.man.per_regi_list_schema import (
    PerRegiListItem,
    PerRegiListResponse,
)


class PerRegiListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        lot_div_no: str,
    ) -> PerRegiListResponse:
        sql = """
        EXEC dbo.SP_MAN_PER_REGI_LIST
             @CHNL_CD    = ?
           , @LOT_DIV_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, lot_div_no))
        rows = cur.fetchall()

        if not rows:
            return PerRegiListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[PerRegiListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PerRegiListItem(**normalized))

        return PerRegiListResponse(items=items, count=len(items))