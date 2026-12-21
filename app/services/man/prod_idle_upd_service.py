from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.man.prod_idle_upd_schema import (
    ProdIdleUpdRequest,
    ProdIdleUpdResponse,
)


class ProdIdleUpdService:
    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        upd_usr_id: str,
        payload: ProdIdleUpdRequest,
    ) -> ProdIdleUpdResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_IDLE_UPD
             @CHNL_CD      = ?
           , @PROC_LOT_NO  = ?
           , @IDLE_BAD_CD  = ?
           , @IDLE_MNTS    = ?
           , @IDLE_RMK     = ?
           , @UPD_USR_ID   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.proc_lot_no,
            payload.idle_bad_cd,
            payload.idle_mnts,
            payload.idle_rmk,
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
            return ProdIdleUpdResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
            )

        return ProdIdleUpdResponse(**result_row)
