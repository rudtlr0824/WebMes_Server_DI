from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.man.prod_pln_del_schema import (
    ProdPlnDelRequest,
    ProdPlnDelResponse,
)


class ProdPlnDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        payload: ProdPlnDelRequest,
    ) -> ProdPlnDelResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_PLN_DEL
             @CHNL_CD     = ?
           , @LOT_DIV_NO  = ?
           , @LOT_DIV_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.lot_div_no,
            payload.lot_div_seq,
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
            return ProdPlnDelResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                lot_div_no=payload.lot_div_no,
                lot_div_seq=payload.lot_div_seq,
            )

        return ProdPlnDelResponse(**result_row)