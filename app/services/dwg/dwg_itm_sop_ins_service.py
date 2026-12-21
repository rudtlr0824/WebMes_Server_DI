from __future__ import annotations

import base64
import binascii

from fastapi import HTTPException

from app.schemas.dwg.dwg_itm_sop_ins_schema import (
    DwgItmSopInsRequest,
    DwgItmSopInsResponse,
)
from sqlalchemy.orm import Session


class DwgItmSopInsService:
    @staticmethod
    def create(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: DwgItmSopInsRequest,
    ) -> DwgItmSopInsResponse:
        file_bytes = None
        if payload.wrk_doc_file is not None:
            try:
                file_bytes = base64.b64decode(payload.wrk_doc_file, validate=True)
                if base64.b64encode(file_bytes).decode("ascii") != payload.wrk_doc_file:
                    raise ValueError("Non-canonical Base64")
            except (binascii.Error, ValueError) as exc:
                raise HTTPException(
                    status_code=422,
                    detail="wrk_doc_file: 올바른 표준 Base64 문자열이 필요합니다.",
                ) from exc

        sql = """
        EXEC dbo.SP_DWG_ITM_SOP_INS
             @CHNL_CD        = ?
           , @ITM_CD         = ?
           , @WRK_DOC_FILE   = ?
           , @WRK_DOC_FILE_NM = ?
           , @WRK_DOC_RMK    = ?
           , @WRK_DOC_NM     = ?
           , @DELT_FLG       = ?
           , @CRE_USR_ID     = ?
           , @UPD_USR_ID     = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            file_bytes,
            payload.wrk_doc_file_nm,
            payload.wrk_doc_rmk,
            payload.wrk_doc_nm,
            payload.delt_flg,
            login_usr_id,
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
                    normalized = {key.lower(): value for key, value in data.items()}

                    if "rtn_cd" in normalized and "rtn_msg" in normalized:
                        result_row = normalized
                        break

            if not cur.nextset():
                break

        raw_conn.commit()

        if not result_row:
            return DwgItmSopInsResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
            )

        return DwgItmSopInsResponse(**result_row)
