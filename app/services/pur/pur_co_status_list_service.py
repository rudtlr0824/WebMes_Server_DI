# app/services/pur/pur_co_status_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_co_status_list_schema import PurCoStatusListReq, PurCoStatusListItem


class PurCoStatusListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurCoStatusListReq) -> list[PurCoStatusListItem]:
        sql = """
        EXEC dbo.SP_PUR_CO_STATUS_LIST
             @CHNL_CD = ?
           , @FM_DT   = ?
           , @TO_DT   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, req.fm_dt, req.to_dt))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[PurCoStatusListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PurCoStatusListItem(**normalized))

        return items
