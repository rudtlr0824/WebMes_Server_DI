from __future__ import annotations

import base64
import binascii

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_itm_sop_upd_schema import (
    DwgItmSopUpdRequest,
    DwgItmSopUpdResponse,
)


class DwgItmSopUpdService:
    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        upd_usr_id: str,
        payload: DwgItmSopUpdRequest,
    ) -> DwgItmSopUpdResponse:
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
        EXEC dbo.SP_DWG_ITM_SOP_UPD
             @CHNL_CD        = ?
           , @ITM_CD         = ?
           , @ITM_WRK_DOC_SEQ = ?
           , @WRK_DOC_NM     = ?
           , @WRK_DOC_FILE   = ?
           , @WRK_DOC_RMK    = ?
           , @WRK_DOC_FILE_NM = ?
           , @DELT_FLG       = ?
           , @UPD_USR_ID     = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            # 기존 프로시저는 모든 컬럼을 덮어쓰므로 생략값을 같은 트랜잭션에서 보존한다.
            cur.execute(
                """
                SELECT WRK_DOC_NM, WRK_DOC_FILE, WRK_DOC_FILE_NM, WRK_DOC_RMK, DELT_FLG
                FROM dbo.TB_CD_ITM_WRK_DOC_RVIS WITH (UPDLOCK, HOLDLOCK)
                WHERE CHNL_CD = ? AND ITM_CD = ? AND ITM_WRK_DOC_SEQ = ?
                """,
                (chnl_cd, payload.itm_cd, payload.itm_wrk_doc_seq),
            )
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="도면 이력을 찾을 수 없습니다.")
            values = {desc[0].lower(): value for desc, value in zip(cur.description, row)}
            for field in ('wrk_doc_nm', 'wrk_doc_file', 'wrk_doc_file_nm', 'wrk_doc_rmk', 'delt_flg'):
                if field in payload.model_fields_set:
                    values[field] = file_bytes if field == "wrk_doc_file" else getattr(payload, field)

            # 테이블보다 짧은 프로시저 입력 한도로 기존 문자열이 잘리지 않도록 한다.
            for field, limit in (("wrk_doc_nm", 200), ("wrk_doc_file_nm", 200), ("wrk_doc_rmk", 500)):
                value = values[field]
                if value is not None and len(value.encode("utf-16-le")) // 2 > limit:
                    raise HTTPException(
                        status_code=422 if field in payload.model_fields_set else 409,
                        detail=f"{field}: 프로시저 입력 한도 {limit}자를 초과하여 값을 보존할 수 없습니다.",
                    )

            params = (
                chnl_cd,
                payload.itm_cd,
                payload.itm_wrk_doc_seq,
                values["wrk_doc_nm"],
                values["wrk_doc_file"],
                values["wrk_doc_rmk"],
                values["wrk_doc_file_nm"],
                values["delt_flg"],
                upd_usr_id,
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
                return DwgItmSopUpdResponse(
                    rtn_cd="0",
                    rtn_msg="처리 결과를 받지 못했습니다.",
                    itm_cd=payload.itm_cd,
                    itm_wrk_doc_seq=payload.itm_wrk_doc_seq,
                )

            return DwgItmSopUpdResponse(**result_row)

        except Exception:
            raw_conn.rollback()
            raise
        finally:
            cur.close()
