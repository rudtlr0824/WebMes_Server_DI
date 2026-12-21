from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.cd.mtrl_itm_ins_schema import (
    MtrlItmInsRequest,
    MtrlItmInsResponse,
)


class MtrlItmInsService:
    @staticmethod
    def create(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: MtrlItmInsRequest,
    ) -> MtrlItmInsResponse:
        sql = """
        EXEC dbo.SP_CD_MTRL_ITM_INS
             @CHNL_CD      = ?
           , @ITM_CD       = ?
           , @MTRL_ITM_CD  = ?
           , @USE_QTY      = ?
           , @ROUT_CD      = ?
           , @LOGIN_USR_ID = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.mtrl_itm_cd,
            payload.use_qty,
            payload.rout_cd,
            login_usr_id,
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
            return MtrlItmInsResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                itm_cd=payload.itm_cd,
                mtrl_itm_cd=payload.mtrl_itm_cd,
                mtrl_itm_seq=None,
            )

        return MtrlItmInsResponse(**result_row)