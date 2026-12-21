from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.man.prod_pln_ins_schema import (
    ProdPlnInsRequest,
    ProdPlnInsResponse,
)


class ProdPlnInsService:
    @staticmethod
    def create(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: ProdPlnInsRequest,
    ) -> ProdPlnInsResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_PLN_INS
             @CHNL_CD      = ?
           , @AREA_CD      = ?
           , @ITM_CD       = ?
           , @LOT_DIV_QTY  = ?
           , @MM_RMK       = ?
           , @WRK_EXPT_DT  = ?
           , @WRK_MAN_CD   = ?
           , @LOGIN_USR_ID = ?
           , @PROD_PLN_DT  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.area_cd,
            payload.itm_cd,
            payload.lot_div_qty,
            payload.mm_rmk,
            payload.wrk_expt_dt,
            payload.wrk_man_cd,
            login_usr_id,
            payload.prod_pln_dt,
        )

        cur.execute(sql, params)
        row = cur.fetchone()

        raw_conn.commit()

        if not row:
            return ProdPlnInsResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                lot_div_no=None,
            )

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))
        normalized = {k.lower(): v for k, v in data.items()}

        return ProdPlnInsResponse(**normalized)