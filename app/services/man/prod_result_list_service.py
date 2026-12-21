from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.man.prod_result_list_schema import (
    ProdResultListItem,
    ProdResultListResponse,
)


class ProdResultListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: str,
        to_dt: str,
    ) -> ProdResultListResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_RESULT_LIST
             @CHNL_CD = ?
           , @FM_DT   = ?
           , @TO_DT   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, fm_dt, to_dt))
        rows = cur.fetchall()

        if not rows:
            return ProdResultListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ProdResultListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(ProdResultListItem(**normalized))

        return ProdResultListResponse(items=items, count=len(items))
