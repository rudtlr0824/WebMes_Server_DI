from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.man.prod_mold_del_schema import (
    ProdMoldDelRequest,
    ProdMoldDelResponse,
)


class ProdMoldDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        payload: ProdMoldDelRequest,
    ) -> ProdMoldDelResponse:
        sql = """
        EXEC dbo.SP_MAN_PROD_MOLD_DEL
             @CHNL_CD      = ?
           , @PROC_LOT_NO  = ?
           , @MOLD_INSP_CD = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.proc_lot_no,
            payload.mold_insp_cd,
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
            return ProdMoldDelResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
            )

        return ProdMoldDelResponse(**result_row)
