from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.cd.itm_rout_seq_upd_schema import (
    ItmRoutSeqUpdRequest,
    ItmRoutSeqUpdResponse,
)


class ItmRoutSeqUpdService:
    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        upd_usr_id: str,
        payload: ItmRoutSeqUpdRequest,
    ) -> ItmRoutSeqUpdResponse:
        sql = """
        EXEC dbo.SP_CD_ITM_ROUT_SEQ_UPD
             @CHNL_CD    = ?
           , @ITM_CD     = ?
           , @ROUT_CD    = ?
           , @ROUT_SEQ   = ?
           , @UPD_USR_ID = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.rout_cd,
            payload.rout_seq,
            upd_usr_id,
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
            return ItmRoutSeqUpdResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                itm_cd=payload.itm_cd,
                rout_cd=payload.rout_cd,
                rout_seq=payload.rout_seq,
            )

        return ItmRoutSeqUpdResponse(**result_row)