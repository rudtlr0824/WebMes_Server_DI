from __future__ import annotations

from typing import List
from sqlalchemy.orm import Session

from app.schemas.sal.rt_result_list_schema import RtResultListItem, RtResultListResponse


class RtResultListService:
    @staticmethod
    def list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> RtResultListResponse:
        sql = """
        EXEC dbo.SP_SAL_RT_RESULT_LIST
             @CHNL_CD      = ?
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd))
        rows = cur.fetchall()

        # 결과가 없으면 description이 없을 수 있으니 방어
        if not rows:
            return RtResultListResponse(items=[], count=0)

        cols = [desc[0] for desc in cur.description]  # DB 컬럼명 그대로(대문자)
        items: List[RtResultListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}  # snake_case 소문자 키로 매핑

            items.append(RtResultListItem(**normalized))

        return RtResultListResponse(items=items, count=len(items))