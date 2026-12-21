# app/services/pur/pur_mrp_ord_mst_list_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_mrp_ord_mst_list_schema import PurMrpOrdMstListReq, PurMrpOrdMstListItem


class PurMrpOrdMstListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: PurMrpOrdMstListReq) -> list[PurMrpOrdMstListItem]:
        """
        MRP발주서등록(마스터) 목록 조회
        - chnl_cd: 로그인 정보에서 주입
        - req: fm_dt, to_dt, area_cd, sl_rlse_no
        - sl_rlse_no 가 없으면 판매출고 미연계(PUR_SL_RLSE_NO IS NULL) 발주만 조회
        """

        # ✅ 날짜는 DATE 로 전달 (SP 에서 TO_DT + 1일 미만으로 비교)
        sql = """
        EXEC dbo.SP_PUR_MRP_ORD_MST_LIST
           @CHNL_CD    = ?
         , @AREA_CD    = ?
         , @SL_RLSE_NO = ?
         , @FM_DT      = ?
         , @TO_DT      = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, req.area_cd, req.sl_rlse_no, req.fm_dt, req.to_dt))
        rows = cur.fetchall()

        # 결과 컬럼명 기반 dict 변환
        cols = [desc[0] for desc in cur.description]
        items: list[PurMrpOrdMstListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}  # snake_case(소문자) 매핑
            items.append(PurMrpOrdMstListItem(**normalized))

        return items
