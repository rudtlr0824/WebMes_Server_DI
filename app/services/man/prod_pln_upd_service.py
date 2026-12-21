from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.man.prod_pln_upd_schema import (
    ProdPlnUpdRequest,
    ProdPlnUpdResponse,
)


class ProdPlnUpdService:
    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        upd_usr_id: str,
        payload: ProdPlnUpdRequest,
    ) -> ProdPlnUpdResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_PLN_UPD
             @CHNL_CD      = ?
           , @LOT_DIV_NO   = ?
           , @LOT_DIV_SEQ  = ?
           , @ITM_CD       = ?
           , @LOT_DIV_QTY  = ?
           , @MM_RMK       = ?
           , @MAKE_END_DT  = ?
           , @PROD_PLN_DT  = ?
           , @DY_NGT_FLG   = ?
           , @WRK_MAN_CD   = ?
           , @UPD_USR_ID   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.lot_div_no,
            payload.lot_div_seq,
            payload.itm_cd,
            payload.lot_div_qty,
            payload.mm_rmk,
            payload.make_end_dt,
            payload.prod_pln_dt,
            payload.dy_ngt_flg,
            payload.wrk_man_cd,
            upd_usr_id,
        )

        cur.execute(sql, params)

        result_row = None
        result_cols = None

        while True:
            if cur.description:
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()

                if rows:
                    data = dict(zip(cols, rows[0]))
                    normalized = {k.lower(): v for k, v in data.items()}

                    # 최종적으로 우리가 원하는 결과셋인지 확인
                    if "rtn_cd" in normalized and "rtn_msg" in normalized:
                        result_row = normalized
                        break

            if not cur.nextset():
                break

        raw_conn.commit()

        if not result_row:
            return ProdPlnUpdResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다. 트리거나 추가 결과셋을 확인하세요.",
                lot_div_no=payload.lot_div_no,
                lot_div_seq=payload.lot_div_seq,
            )

        return ProdPlnUpdResponse(**result_row)