from __future__ import annotations

import base64
import binascii

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_eq_dwg_ins_schema import (
    DwgEqDwgInsRequest,
    DwgEqDwgInsResponse,
)


class DwgEqDwgInsService:
    @staticmethod
    def create(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: DwgEqDwgInsRequest,
    ) -> DwgEqDwgInsResponse:
        file_bytes = None
        if payload.eq_file is not None:
            try:
                file_bytes = base64.b64decode(payload.eq_file, validate=True)
                if base64.b64encode(file_bytes).decode("ascii") != payload.eq_file:
                    raise ValueError("Non-canonical Base64")
            except (binascii.Error, ValueError) as exc:
                raise HTTPException(
                    status_code=422,
                    detail="eq_file: 올바른 표준 Base64 문자열이 필요합니다.",
                ) from exc

        sql = """
        EXEC dbo.SP_DWG_EQ_DWG_INS
             @CHNL_CD    = ?
           , @PROD_EQ_NO = ?
           , @EQ_NM      = ?
           , @EQ_FILE_NM = ?
           , @EQ_RMK     = ?
           , @EQ_FILE    = ?
           , @DELT_FLG   = ?
           , @CRE_USR_ID = ?
           , @UPD_USR_ID = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.prod_eq_no,
            payload.eq_nm,
            payload.eq_file_nm,
            payload.eq_rmk,
            file_bytes,
            payload.delt_flg,
            login_usr_id,
            login_usr_id,
        )

        cur.execute(sql, params)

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
            return DwgEqDwgInsResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
                prod_eq_no=payload.prod_eq_no,
            )

        return DwgEqDwgInsResponse(**result_row)
