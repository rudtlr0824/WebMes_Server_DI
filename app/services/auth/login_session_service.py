from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import decode_refresh_token


class LoginSessionStatus:
    ACTIVE = "ACTIVE"
    REPLACED = "REPLACED"
    ENDED = "ENDED"
    INVALID = "INVALID"


class LoginSessionService:
    @staticmethod
    def get_status(*, db: Session, payload: dict) -> str:
        chnl_cd = payload.get("chnlCd")
        usr_id = payload.get("usrId") or payload.get("sub")
        lgin_guid = payload.get("lginGuid")

        if not chnl_cd or not usr_id or not lgin_guid:
            return LoginSessionStatus.INVALID

        login_row = db.execute(
            text("""
                SELECT LGIN_END_DT
                FROM TB_SYS_USR_LGIN
                WHERE CHNL_CD = :chnl_cd
                  AND PGM_CLSS_CD = :pgm_clss_cd
                  AND LGIN_USR_ID = :usr_id
                  AND LGIN_GUID = :lgin_guid
            """),
            {
                "chnl_cd": chnl_cd,
                "pgm_clss_cd": "A",
                "usr_id": usr_id,
                "lgin_guid": lgin_guid,
            },
        ).fetchone()

        active_token_rows = db.execute(
            text("""
                SELECT REFRESH_TOKEN
                FROM TB_SYS_REFRESH_TOKEN
                WHERE CHNL_CD = :chnl_cd
                  AND USR_ID = :usr_id
                  AND REVOKED_YN = 'N'
                  AND EXPIRES_AT >= GETDATE()
            """),
            {
                "chnl_cd": chnl_cd,
                "usr_id": usr_id,
            },
        ).fetchall()

        active_guids = set()
        for token_row in active_token_rows:
            refresh_payload = decode_refresh_token(token_row.REFRESH_TOKEN)
            if refresh_payload and refresh_payload.get("lginGuid"):
                active_guids.add(refresh_payload["lginGuid"])

        if (
            login_row is not None
            and login_row.LGIN_END_DT is None
            and lgin_guid in active_guids
        ):
            return LoginSessionStatus.ACTIVE

        if active_guids and lgin_guid not in active_guids:
            return LoginSessionStatus.REPLACED

        if login_row is not None:
            return LoginSessionStatus.ENDED

        return LoginSessionStatus.INVALID
