from __future__ import annotations

import base64

from typing import List

from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_itm_dwg_dtl_list_schema import (
    ManItmDwgDtlListItem,
    ManItmDwgDtlListResponse,
)


class ManItmDwgDtlListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> ManItmDwgDtlListResponse:
        sql = """
        EXEC dbo.SP_DWG_ITM_DWG_DTL_LIST
             @CHNL_CD = ?
           , @ITM_CD  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, itm_cd))
        rows = cur.fetchall()

        if not rows:
            return ManItmDwgDtlListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[ManItmDwgDtlListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            file_data = normalized.get("dwg_file")
            normalized["dwg_file"] = (
                base64.b64encode(file_data).decode("ascii")
                if file_data is not None else None
            )
            items.append(ManItmDwgDtlListItem(**normalized))

        return ManItmDwgDtlListResponse(items=items, count=len(items))
