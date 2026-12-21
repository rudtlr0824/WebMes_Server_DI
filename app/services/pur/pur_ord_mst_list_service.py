# app/services/pur/pur_ord_mst_list_service.py
from __future__ import annotations

from datetime import datetime, time
from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_mst_list_schema import PurOrdMstListReq, PurOrdMstListItem


class PurOrdMstService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurOrdMstListReq) -> list[PurOrdMstListItem]:
        """
        발주서등록(마스터) 목록 조회
        - chnl_cd: 로그인 정보에서 주입
        - req: fm_dt, to_dt, area_cd, co_cd
        """

        # ✅ 날짜를 "해당 일자 00:00:00 ~ 23:59:59.999999" 범위로 변환
        fm_dt = datetime.combine(req.fm_dt, time.min)
        to_dt = datetime.combine(req.to_dt, time.max)

        # ✅ 파라미터 4개면 ? 도 반드시 4개
        sql = """
        EXEC dbo.SP_PUR_ORD_MST_LIST
           @CHNL_CD = ?
         , @AREA_CD = ?
         , @CO_CD = ?
         , @FM_DT   = ?
         , @TO_DT   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        # ✅ 전달 파라미터도 5개 (chnl_cd, area_cd, co_cd, fm_dt, to_dt)
        cur.execute(sql, (chnl_cd, req.area_cd, req.co_cd, fm_dt, to_dt))
        rows = cur.fetchall()

        # 결과 컬럼명 기반 dict 변환
        cols = [desc[0] for desc in cur.description]  # 보통 대문자/그대로 옴
        items: list[PurOrdMstListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}  # snake_case(소문자) 매핑
            items.append(PurOrdMstListItem(**normalized))

        return items
