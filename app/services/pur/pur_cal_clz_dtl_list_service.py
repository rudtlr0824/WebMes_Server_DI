# app/services/pur/pur_cal_clz_dtl_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_cal_clz_dtl_list_schema import PurCalClzDtlListReq, PurCalClzDtlListItem


class PurCalClzDtlListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurCalClzDtlListReq) -> list[PurCalClzDtlListItem]:
        sql = """
        EXEC dbo.SP_PUR_CAL_CLZ_DTL_LIST
             @CHNL_CD = ?
           , @CO_CD   = ?
           , @FM_DT   = ?
           , @CLZ_FLG = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, req.co_cd, req.fm_dt, req.clz_flg))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[PurCalClzDtlListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PurCalClzDtlListItem(**normalized))

        return items
