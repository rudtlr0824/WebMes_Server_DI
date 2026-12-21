from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.cd.itm_rout_list_schema import (
    ItmRoutListItem,
    ItmRoutListResponse,
)


class ItmRoutListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> ItmRoutListResponse:
        sql = """
        EXEC dbo.SP_CD_ITM_ROUT_LIST
             @CHNL_CD = ?
           , @ITM_CD  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, itm_cd))
        rows = cur.fetchall()

        if not rows:
            return ItmRoutListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ItmRoutListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(ItmRoutListItem(**normalized))

        return ItmRoutListResponse(items=items, count=len(items))