from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.sal.sl_dtl_list_schema import SlDtlListItem


class SlDtlListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, sl_rlse_no: str) -> list[SlDtlListItem]:
        sql = """
        EXEC dbo.SP_SAL_SL_DTL_LIST
            @CHNL_CD    = ?
           , @SL_RLSE_NO = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(sql, (chnl_cd, sl_rlse_no))
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]  # 대문자 컬럼명 기준
        items: list[SlDtlListItem] = []

        for row in rows:
            data = dict(zip(cols, row))

            # Pydantic 필드명은 snake_case로(소문자) 맞춰주기
            # => keys를 소문자로 변환해서 매핑
            normalized = {k.lower(): v for k, v in data.items()}
            normalized["inReqDt"] = normalized.pop("in_req_dt", None)
            items.append(SlDtlListItem(**normalized))

        return items
