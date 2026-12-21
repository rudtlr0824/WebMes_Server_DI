from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.man.prod_order_dtl_del_schema import (
    ProdOrderDtlDelRequest,
    ProdOrderDtlDelResponse,
)


class ProdOrderDtlDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        payload: ProdOrderDtlDelRequest,
    ) -> ProdOrderDtlDelResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_ORDER_DTL_DEL
             @CHNL_CD     = ?
           , @LOT_DIV_NO  = ?
           , @LOT_DIV_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()
        cur.execute(
            sql,
            (chnl_cd, payload.lot_div_no, payload.lot_div_seq),
        )

        result_row = None
        while True:
            if cur.description:
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                if rows:
                    normalized = {
                        key.lower(): value
                        for key, value in dict(zip(cols, rows[0])).items()
                    }
                    if "rtn_cd" in normalized and "rtn_msg" in normalized:
                        result_row = normalized
                        break
            if not cur.nextset():
                break

        raw_conn.commit()

        if not result_row:
            return ProdOrderDtlDelResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                lot_div_no=payload.lot_div_no,
                lot_div_seq=payload.lot_div_seq,
            )

        return ProdOrderDtlDelResponse(**result_row)
