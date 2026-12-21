from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_itm_mst_list_schema import (
    ManItmMstListItem,
    ManItmMstListResponse,
)


class ManItmMstListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        itm_grp_clss_cd: str | None = None,
    ) -> ManItmMstListResponse:
        sql = """
        EXEC dbo.SP_DWG_ITM_MST_LIST
             @CHNL_CD = ?
           , @ITM_GRP_CLSS_CD = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, itm_grp_clss_cd))
        rows = cur.fetchall()

        if not rows:
            return ManItmMstListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ManItmMstListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(ManItmMstListItem(**normalized))

        return ManItmMstListResponse(items=items, count=len(items))
