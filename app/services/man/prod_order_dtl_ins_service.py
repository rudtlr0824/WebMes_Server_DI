from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.man.prod_order_dtl_ins_schema import (
    ProdOrderDtlInsRequest,
    ProdOrderDtlInsResponse,
)


class ProdOrderDtlInsService:
    @staticmethod
    def create(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: ProdOrderDtlInsRequest,
    ) -> ProdOrderDtlInsResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_ORDER_DTL_INS
             @CHNL_CD      = ?
           , @SL_RLSE_NO   = ?
           , @SL_RLSE_SEQ  = ?
           , @ITM_CD       = ?
           , @LOT_DIV_QTY  = ?
           , @MM_RMK       = ?
           , @MAKE_END_DT  = ?
           , @WRK_MAN_CD   = ?
           , @PROD_PLN_DT  = ?
           , @DY_NGT_FLG   = ?
           , @LOGIN_USR_ID = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.sl_rlse_no,
            payload.sl_rlse_seq,
            payload.itm_cd,
            payload.lot_div_qty,
            payload.mm_rmk,
            payload.make_end_dt,
            payload.wrk_man_cd,
            payload.prod_pln_dt,
            payload.dy_ngt_flg,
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
            return ProdOrderDtlInsResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                lot_div_no=None,
                sl_rlse_seq=payload.sl_rlse_seq,
            )

        return ProdOrderDtlInsResponse(**result_row)