from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_mold_dwg_del_schema import (
    DwgMoldDwgDelRequest,
    DwgMoldDwgDelResponse,
)


class DwgMoldDwgDelService:
    @staticmethod
    def delete(
        *,
        db: Session,
        chnl_cd: str,
        payload: DwgMoldDwgDelRequest,
    ) -> DwgMoldDwgDelResponse:
        sql = """
        EXEC dbo.SP_DWG_MOLD_DWG_DEL
             @CHNL_CD      = ?
           , @MOLD_NO      = ?
           , @ITM_MOLD_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        cur.execute(
            sql,
            (
                chnl_cd,
                payload.mold_no,
                payload.itm_mold_seq,
            ),
        )

        result_row = None

        while True:
            if cur.description:
                cols = [description[0] for description in cur.description]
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
            return DwgMoldDwgDelResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                mold_cd=payload.mold_no,
                itm_mold_seq=payload.itm_mold_seq,
            )

        return DwgMoldDwgDelResponse(**result_row)
