# app/services/pur/pur_prc_mtrl_dtl_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_prc_mtrl_dtl_list_schema import PurPrcMtrlDtlListReq, PurPrcMtrlDtlListItem


class PurPrcMtrlDtlListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurPrcMtrlDtlListReq) -> list[PurPrcMtrlDtlListItem]:
        # ✅ 원 쿼리의 <isEqual property="RN" compareValue="1"> 그대로: '1'일 때만 최신(RN=1)만 필터
        rn = "1" if req.only_latest else None

        sql = """
        EXEC dbo.SP_PUR_PRC_MTRL_DTL_LIST
             @CHNL_CD      = ?
           , @ITM_CD       = ?
           , @CO_ITM_CD    = ?
           , @CO_NO        = ?
           , @CNG_APLY_DT  = ?
           , @ITM_BZTP_FLG = ?
           , @RN           = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(
            sql,
            (
                chnl_cd,
                req.itm_cd,
                req.co_itm_cd,
                req.co_no,
                req.cng_aply_dt,
                req.itm_bztp_flg,
                rn,
            ),
        )
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[PurPrcMtrlDtlListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PurPrcMtrlDtlListItem(**normalized))

        return items
