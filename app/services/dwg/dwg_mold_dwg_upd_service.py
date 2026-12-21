from __future__ import annotations

import base64
import binascii

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.dwg.dwg_mold_dwg_upd_schema import (
    DwgMoldDwgUpdRequest,
    DwgMoldDwgUpdResponse,
)


class DwgMoldDwgUpdService:
    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        upd_usr_id: str,
        payload: DwgMoldDwgUpdRequest,
    ) -> DwgMoldDwgUpdResponse:
        file_bytes = None
        if payload.mold_file is not None:
            try:
                file_bytes = base64.b64decode(payload.mold_file, validate=True)
                if base64.b64encode(file_bytes).decode("ascii") != payload.mold_file:
                    raise ValueError("Non-canonical Base64")
            except (binascii.Error, ValueError) as exc:
                raise HTTPException(
                    status_code=422,
                    detail="mold_file: 올바른 표준 Base64 문자열이 필요합니다.",
                ) from exc

        sql = """
        EXEC dbo.SP_DWG_MOLD_DWG_UPD
             @CHNL_CD      = ?
           , @MOLD_NO      = ?
           , @ITM_MOLD_SEQ = ?
           , @MOLD_NM      = ?
           , @MOLD_FILE    = ?
           , @MOLD_FILE_NM = ?
           , @MOLD_RMK     = ?
           , @DELT_FLG     = ?
           , @UPD_USR_ID   = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            # 기존 프로시저는 모든 컬럼을 덮어쓰므로 생략값을 같은 트랜잭션에서 보존한다.
            cur.execute(
                """
                SELECT MOLD_NM, MOLD_FILE, MOLD_FILE_NM, MOLD_RMK, DELT_FLG
                FROM dbo.TB_CD_ITM_MOLD_RVIS WITH (UPDLOCK, HOLDLOCK)
                WHERE CHNL_CD = ? AND MOLD_CD = ? AND ITM_MOLD_SEQ = ?
                """,
                (chnl_cd, payload.mold_no, payload.itm_mold_seq),
            )
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="도면 이력을 찾을 수 없습니다.")
            values = {desc[0].lower(): value for desc, value in zip(cur.description, row)}
            for field in ('mold_nm', 'mold_file', 'mold_file_nm', 'mold_rmk', 'delt_flg'):
                if field in payload.model_fields_set:
                    values[field] = file_bytes if field == "mold_file" else getattr(payload, field)

            # 테이블보다 짧은 프로시저 입력 한도로 기존 문자열이 잘리지 않도록 한다.
            for field, limit in (("mold_nm", 200), ("mold_file_nm", 200), ("mold_rmk", 500)):
                value = values[field]
                if value is not None and len(value.encode("utf-16-le")) // 2 > limit:
                    raise HTTPException(
                        status_code=422 if field in payload.model_fields_set else 409,
                        detail=f"{field}: 프로시저 입력 한도 {limit}자를 초과하여 값을 보존할 수 없습니다.",
                    )

            params = (
                chnl_cd,
                payload.mold_no,
                payload.itm_mold_seq,
                values["mold_nm"],
                values["mold_file"],
                values["mold_file_nm"],
                values["mold_rmk"],
                values["delt_flg"],
                upd_usr_id,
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
                return DwgMoldDwgUpdResponse(
                    rtn_cd="0",
                    rtn_msg="처리 결과를 받지 못했습니다.",
                    mold_cd=payload.mold_no,
                    itm_mold_seq=payload.itm_mold_seq,
                )

            return DwgMoldDwgUpdResponse(**result_row)

        except Exception:
            raw_conn.rollback()
            raise
        finally:
            cur.close()
