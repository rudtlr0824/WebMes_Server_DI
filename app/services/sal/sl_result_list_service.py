from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.sal.sl_result_list_schema import SlResultListReq, SlResultListItem


class SlResultListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, req: SlResultListReq) -> list[SlResultListItem]:
        sql = """
        EXEC dbo.SP_SAL_SL_RESULT_LIST
             @CHNL_CD = ?
           , @FM_DT   = ?
           , @TO_DT   = ?
           , @AREA_CD = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        # date -> 'YYYY-MM-DD' 문자열로 전달 (프로시저가 VARCHAR(10) 기대)
        params = (
            chnl_cd,
            req.fm_dt.isoformat(),
            req.to_dt.isoformat(),
            req.area_cd,
        )

        cur.execute(sql, params)
        rows = cur.fetchall()

        cols = [desc[0] for desc in cur.description]
        items: list[SlResultListItem] = []

        for row in rows:
            data = dict(zip(cols, row))
            normalized = {k.lower(): v for k, v in data.items()}
            items.append(SlResultListItem(**normalized))

        return items