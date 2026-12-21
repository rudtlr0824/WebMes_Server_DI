from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.cd.mtrl_itm_upd_schema import (
    MtrlItmUpdRequest,
    MtrlItmUpdResponse,
)


class MtrlItmUpdService:
    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        upd_usr_id: str,
        payload: MtrlItmUpdRequest,
    ) -> MtrlItmUpdResponse:
        sql = """
        EXEC dbo.SP_CD_MTRL_ITM_UPD
             @CHNL_CD      = ?
           , @ITM_CD       = ?
           , @MTRL_ITM_CD  = ?
           , @MTRL_ITM_SEQ = ?
           , @USE_QTY      = ?
           , @UPD_USR_ID   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.mtrl_itm_cd,
            payload.mtrl_itm_seq,
            payload.use_qty,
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
            return MtrlItmUpdResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                itm_cd=payload.itm_cd,
                mtrl_itm_cd=payload.mtrl_itm_cd,
                mtrl_itm_seq=payload.mtrl_itm_seq,
            )

        return MtrlItmUpdResponse(**result_row)