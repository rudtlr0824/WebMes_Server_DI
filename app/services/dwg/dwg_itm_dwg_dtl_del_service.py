from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_itm_dwg_dtl_del_schema import (
    ManItmDwgDtlDelRequest,
    ManItmDwgDtlDelResponse,
)


class ManItmDwgDtlDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        payload: ManItmDwgDtlDelRequest,
    ) -> ManItmDwgDtlDelResponse:
        sql = """
        EXEC dbo.SP_DWG_ITM_DWG_DTL_DEL
             @CHNL_CD     = ?
           , @ITM_CD      = ?
           , @ITM_DWG_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.itm_dwg_seq,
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
            return ManItmDwgDtlDelResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                itm_cd=payload.itm_cd,
                itm_dwg_seq=payload.itm_dwg_seq,
            )

        return ManItmDwgDtlDelResponse(**result_row)
