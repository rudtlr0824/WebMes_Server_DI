from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.cd.mtrl_itm_list_schema import (
    MtrlItmListItem,
    MtrlItmListResponse,
)


class MtrlItmListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> MtrlItmListResponse:
        sql = """
        EXEC dbo.SP_CD_MTRL_ITM_LIST
             @CHNL_CD = ?
           , @ITM_CD  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, itm_cd))
        rows = cur.fetchall()

        if not rows:
            return MtrlItmListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[MtrlItmListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(MtrlItmListItem(**normalized))

        return MtrlItmListResponse(items=items, count=len(items))