from __future__ import annotations

import base64

from typing import List

from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_itm_sop_list_schema import (
    DwgItmSopListItem,
    DwgItmSopListResponse,
)


class DwgItmSopListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
    ) -> DwgItmSopListResponse:
        sql = """
        EXEC dbo.SP_DWG_ITM_SOP_LIST
             @CHNL_CD = ?
           , @ITM_CD  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, itm_cd))
        rows = cur.fetchall()

        if not rows:
            return DwgItmSopListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]
        items: List[DwgItmSopListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {key.lower(): value for key, value in data.items()}
            file_data = normalized.get("wrk_doc_file")
            normalized["wrk_doc_file"] = (
                base64.b64encode(file_data).decode("ascii")
                if file_data is not None else None
            )
            items.append(DwgItmSopListItem(**normalized))

        return DwgItmSopListResponse(items=items, count=len(items))
