# app/services/pur/pur_ord_result_list_service.py
from __future__ import annotations

from datetime import datetime, time
from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_result_list_schema import PurOrdResultListReq, PurOrdResultListItem


class PurOrdResultListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurOrdResultListReq) -> list[PurOrdResultListItem]:
        """
        발주현황 목록 조회
        - chnl_cd: 로그인 정보에서 주입
        - req: fm_dt, to_dt(필수) / area_cd, pur_co_cd, pur_clz_flg(선택)
        """

        # ✅ 날짜를 "해당 일자 00:00:00 ~ 23:59:59.999999" 범위로 변환
        fm_dt = datetime.combine(req.fm_dt, time.min)
        to_dt = datetime.combine(req.to_dt, time.max)

        sql = """
        EXEC dbo.SP_PUR_ORD_RESULT_LIST
             @CHNL_CD     = ?
           , @FM_DT       = ?
           , @TO_DT       = ?
           , @AREA_CD     = ?
           , @PUR_CO_CD   = ?
           , @PUR_CLZ_FLG = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, fm_dt, to_dt, req.area_cd, req.pur_co_cd, req.pur_clz_flg))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[PurOrdResultListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(PurOrdResultListItem(**normalized))

        return items
