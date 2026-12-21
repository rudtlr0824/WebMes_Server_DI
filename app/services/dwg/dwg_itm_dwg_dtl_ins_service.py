from __future__ import annotations

import base64
import binascii

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_itm_dwg_dtl_ins_schema import (
    ManItmDwgDtlInsRequest,
    ManItmDwgDtlInsResponse,
)


class ManItmDwgDtlInsService:
    @staticmethod
    def create(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: ManItmDwgDtlInsRequest,
    ) -> ManItmDwgDtlInsResponse:
        file_bytes = None
        if payload.dwg_file is not None:
            try:
                file_bytes = base64.b64decode(payload.dwg_file, validate=True)
                if base64.b64encode(file_bytes).decode("ascii") != payload.dwg_file:
                    raise ValueError("Non-canonical Base64")
            except (binascii.Error, ValueError) as exc:
                raise HTTPException(
                    status_code=422,
                    detail="dwg_file: 올바른 표준 Base64 문자열이 필요합니다.",
                ) from exc

        sql = """
        EXEC dbo.SP_DWG_ITM_DWG_DTL_INS
             @CHNL_CD     = ?
           , @ITM_CD      = ?
           , @DWG_NM      = ?
           , @DWG_FILE    = ?
           , @DWG_FILE_NM = ?
           , @DWG_RMK     = ?
           , @DELT_FLG    = ?
           , @CRE_USR_ID  = ?
           , @UPD_USR_ID  = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.dwg_nm,
            file_bytes,
            payload.dwg_file_nm,
            payload.dwg_rmk,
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
                    normalized = {k.lower(): v for k, v in data.items()}

                    if "rtn_cd" in normalized and "rtn_msg" in normalized:
                        result_row = normalized
                        break

            if not cur.nextset():
                break

        raw_conn.commit()

        if not result_row:
            return ManItmDwgDtlInsResponse(
                rtn_cd="0",
                rtn_msg="처리 결과를 받지 못했습니다.",
            )

        return ManItmDwgDtlInsResponse(**result_row)
