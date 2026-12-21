# app/services/pur/mtrl_calc_dtl_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.mtrl_calc_dtl_list_schema import MtrlCalcDtlListReq, MtrlCalcDtlListItem


class MtrlCalcDtlListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: MtrlCalcDtlListReq) -> list[MtrlCalcDtlListItem]:
        # ✅ 순번 목록은 콤마 구분 문자열로 넘기고, 프로시저에서 STRING_SPLIT으로 IN 절 처리
        a_sl_rlse_seq = None
        if req.a_sl_rlse_seq:
            a_sl_rlse_seq = ",".join(str(seq) for seq in req.a_sl_rlse_seq)

        sql = """
        EXEC dbo.SP_PUR_MTRL_CALC_DTL_LIST
             @CHNL_CD       = ?
           , @SL_RLSE_NO    = ?
           , @A_SL_RLSE_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, req.sl_rlse_no, a_sl_rlse_seq))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[MtrlCalcDtlListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(MtrlCalcDtlListItem(**normalized))

        return items
