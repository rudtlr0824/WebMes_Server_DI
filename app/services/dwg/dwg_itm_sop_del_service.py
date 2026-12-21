from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_itm_sop_del_schema import (
    DwgItmSopDelRequest,
    DwgItmSopDelResponse,
)


class DwgItmSopDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        payload: DwgItmSopDelRequest,
    ) -> DwgItmSopDelResponse:
        sql = """
        EXEC dbo.SP_DWG_ITM_SOP_DEL
             @CHNL_CD         = ?
           , @ITM_CD          = ?
           , @ITM_WRK_DOC_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.itm_wrk_doc_seq,
        )

        cur.execute(sql, params)

        result_row = None

        while True:
            if cur.description:
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()

                if rows:
                    data = dict(zip(cols, rows[0]))
                    normalized = {key.lower(): value for key, value in data.items()}

                    if "rtn_cd" in normalized and "rtn_msg" in normalized:
                        result_row = normalized
                        break

            if not cur.nextset():
                break

        raw_conn.commit()

        if not result_row:
            return DwgItmSopDelResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                itm_cd=payload.itm_cd,
                itm_wrk_doc_seq=payload.itm_wrk_doc_seq,
            )

        return DwgItmSopDelResponse(**result_row)
