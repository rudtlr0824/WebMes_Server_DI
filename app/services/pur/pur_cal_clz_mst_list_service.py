# app/services/pur/pur_cal_clz_mst_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_cal_clz_mst_list_schema import PurCalClzMstListReq, PurCalClzMstListItem


class PurCalClzMstListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurCalClzMstListReq) -> list[PurCalClzMstListItem]:
        sql = """
        EXEC dbo.SP_PUR_CAL_CLZ_MST_LIST
             @CHNL_CD = ?
           , @FM_DT   = ?
           , @CO_CD   = ?
           , @CLZ_FLG = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, req.fm_dt, req.co_cd, req.clz_flg))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[PurCalClzMstListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PurCalClzMstListItem(**normalized))

        return items
