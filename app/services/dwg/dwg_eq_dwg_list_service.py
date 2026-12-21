from __future__ import annotations

import base64

from typing import List

from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_eq_dwg_list_schema import (
    DwgEqDwgListItem,
    DwgEqDwgListResponse,
)


class DwgEqDwgListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        prod_eq_no: str | None,
    ) -> DwgEqDwgListResponse:
        sql = """
        EXEC dbo.SP_DWG_EQ_DWG_LIST
             @CHNL_CD    = ?
           , @PROD_EQ_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, prod_eq_no))
        rows = cur.fetchall()

        if not rows:
            return DwgEqDwgListResponse(items=[], count=0)

        cols = [description[0] for description in cur.description]
        items: List[DwgEqDwgListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {key.lower(): value for key, value in data.items()}
            file_data = normalized.get("eq_file")
            normalized["eq_file"] = (
                base64.b64encode(file_data).decode("ascii")
                if file_data is not None else None
            )
            items.append(DwgEqDwgListItem(**normalized))

        return DwgEqDwgListResponse(items=items, count=len(items))
