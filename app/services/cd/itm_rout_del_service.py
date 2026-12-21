from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.cd.itm_rout_del_schema import (
    ItmRoutDelRequest,
    ItmRoutDelResponse,
)


class ItmRoutDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        payload: ItmRoutDelRequest,
    ) -> ItmRoutDelResponse:
        sql = """
        EXEC dbo.SP_CD_ITM_ROUT_DEL
             @CHNL_CD  = ?
           , @ITM_CD   = ?
           , @ROUT_CD  = ?
           , @ROUT_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.rout_cd,
            payload.rout_seq,
        )

        cur.execute(sql, params)

        result_row = None

        while True:
            if cur.description:
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()

                if rows:
                    data = dict(zip(cols, rows[0]))
                    normalized = {k.lower(): v for k, v in data.items()}

                    if "rtn_cd" in normalized and "rtn_msg" in normalized:
                        result_row = normalized
                        break

            if not cur.nextset():
                break

        raw_conn.commit()

        if not result_row:
            return ItmRoutDelResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                itm_cd=payload.itm_cd,
                rout_cd=payload.rout_cd,
                rout_seq=payload.rout_seq,
            )

        return ItmRoutDelResponse(**result_row)