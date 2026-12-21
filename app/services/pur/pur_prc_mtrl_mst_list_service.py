# app/services/pur/pur_prc_mtrl_mst_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_prc_mtrl_mst_list_schema import PurPrcMtrlMstListReq, PurPrcMtrlMstListItem


class PurPrcMtrlMstListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurPrcMtrlMstListReq) -> list[PurPrcMtrlMstListItem]:
        sql = """
        EXEC dbo.SP_PUR_PRC_MTRL_MST_LIST
             @CHNL_CD         = ?
           , @ITM_GRP_CLSS_CD = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, req.itm_grp_clss_cd))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[PurPrcMtrlMstListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PurPrcMtrlMstListItem(**normalized))

        return items
