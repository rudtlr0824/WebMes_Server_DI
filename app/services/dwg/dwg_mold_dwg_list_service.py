from __future__ import annotations

import base64

from typing import List

from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_mold_dwg_list_schema import (
    DwgMoldDwgListItem,
    DwgMoldDwgListResponse,
)


class DwgMoldDwgListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
        mold_no: str | None,
    ) -> DwgMoldDwgListResponse:
        sql = """
        EXEC dbo.SP_DWG_MOLD_DWG_LIST
             @CHNL_CD = ?
           , @MOLD_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, mold_no))
        rows = cur.fetchall()

        if not rows:
            return DwgMoldDwgListResponse(items=[], count=0)

        cols = [description[0] for description in cur.description]
        items: List[DwgMoldDwgListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {key.lower(): value for key, value in data.items()}
            file_data = normalized.get("mold_file")
            normalized["mold_file"] = (
                base64.b64encode(file_data).decode("ascii")
                if file_data is not None else None
            )
            items.append(DwgMoldDwgListItem(**normalized))

        return DwgMoldDwgListResponse(items=items, count=len(items))
