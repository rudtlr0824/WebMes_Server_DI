from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
from uuid import uuid4

from sqlalchemy.orm import Session
from sqlalchemy import text
import pyodbc

from app.schemas.auth.auth_schema import LoginUser
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    decode_access_token,
)
from app.services.auth.login_session_service import (
    LoginSessionService,
    LoginSessionStatus,
)


logger = logging.getLogger(__name__)
LOGIN_PGM_CLSS_CD = "A"


class AuthService:
    # =====================================================
    # LOGIN
    # =====================================================
    @staticmethod
    def login(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        usr_pwd: str,
    ):
        rtn_cd, rtn_msg, user = AuthService._call_login_proc(
            db=db, chnl_cd=chnl_cd, usr_id=usr_id, usr_pwd=usr_pwd
        )

        if rtn_cd != "OK" or user is None:
            return rtn_cd, rtn_msg, None, None, None

        # ✅ Pydantic 안전 접근
        user_dict = user.dict()
        lgin_guid = str(uuid4())

        access_token = create_access_token(
            subject=user_dict["usrId"],
            chnl_cd=chnl_cd,
            claims={
                "grpId": user_dict.get("grpId", ""),
                "grpNm": user_dict.get("grpNm", ""),
                "usrN1stNm": user_dict.get("usrN1stNm", ""),
                "lginGuid": lgin_guid,
            },
        )

        refresh_token, refresh_exp = create_refresh_token(
            subject=user_dict["usrId"],
            chnl_cd=chnl_cd,
            claims={
                "lginGuid": lgin_guid,
            },
        )

        try:
            AuthService._insert_login_history(
                db=db,
                chnl_cd=chnl_cd,
                usr_id=user_dict["usrId"],
                lgin_guid=lgin_guid,
            )

            AuthService._upsert_refresh_token(
                db=db,
                chnl_cd=chnl_cd,
                usr_id=user_dict["usrId"],
                refresh_token=refresh_token,
                expires_at=refresh_exp.replace(tzinfo=None),
            )

        except Exception:
            db.rollback()
            raise

        return "OK", "로그인 성공", user, access_token, refresh_token

    # =====================================================
    # LOGIN HISTORY INSERT
    # =====================================================
    @staticmethod
    def _insert_login_history(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        lgin_guid: str,
    ) -> None:

        sql = text("""
            EXEC dbo.SP_SYS_LGIN_INSERT
                 @CHNL_CD     = :chnl_cd,
                 @PGM_CLSS_CD = :pgm_clss_cd,
                 @LGIN_USR_ID = :lgin_usr_id,
                 @LGIN_GUID   = :lgin_guid
        """)

        db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "pgm_clss_cd": LOGIN_PGM_CLSS_CD,
                "lgin_usr_id": usr_id,
                "lgin_guid": lgin_guid,
            },
        )


    # =====================================================
    # LOGIN SP CALL
    # =====================================================
    @staticmethod
    def _call_login_proc(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        usr_pwd: str,
    ) -> tuple[str, str, LoginUser | None]:

        sql = """
        EXEC dbo.SP_SYS_CNST_LOGIN
            @CHNL_CD = ?
        , @USR_ID  = ?
        , @USR_PWD = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(sql, (chnl_cd, usr_id, usr_pwd))
            row = cur.fetchone()
            cols = [desc[0] for desc in cur.description]
            data = dict(zip(cols, row))

            # 👉 결과가 없어도 성공 처리
            # (SP가 THROW 안 하면 성공이라고 가정)

            return "OK", "로그인 성공", LoginUser(
                usrId=data.get("USR_ID") or usr_id,
                usrN1stNm=data.get("USR_N1ST_NM"),
            )

        except pyodbc.Error as e:
            msg = str(e)

            if "아이디 또는 비밀번호" in msg:
                return "INVALID_PWD", "비밀번호가 올바르지 않습니다.", None

            sqlstate = e.args[0] if e.args else None
            logger.error(
                "Login database error: error_type=%s sqlstate=%s",
                type(e).__name__,
                sqlstate,
            )
            return "ERR", "로그인 처리 중 오류가 발생했습니다.", None

        finally:
            cur.close()
    # =====================================================
    # REFRESH
    # =====================================================
    @staticmethod
    def refresh(
        *,
        db: Session,
        refresh_token: str,
    ) -> tuple[str, str, str | None, str | None]:

        payload = decode_refresh_token(refresh_token)
        if payload is None:
            return "INVALID_TOKEN", "유효하지 않은 refresh token", None, None

        usr_id = payload["sub"]
        chnl_cd = payload["chnlCd"]

        sql = text("""
            SELECT EXPIRES_AT, REVOKED_YN
            FROM TB_SYS_REFRESH_TOKEN
            WHERE CHNL_CD = :chnl_cd
            AND USR_ID  = :usr_id
            AND REFRESH_TOKEN = :refresh_token
        """)

        row = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "usr_id": usr_id,
            "refresh_token": refresh_token,
        }).fetchone()

        if not row:
            return "INVALID_TOKEN", "로그아웃된 토큰입니다.", None, None

        if row.EXPIRES_AT < datetime.now():
            return "EXPIRED", "Refresh token 만료", None, None

        session_status = LoginSessionService.get_status(db=db, payload=payload)
        if session_status == LoginSessionStatus.REPLACED:
            return (
                "SESSION_REPLACED",
                "다른 곳에서 로그인되어 로그아웃되었습니다.",
                None,
                None,
            )

        if row.REVOKED_YN == "Y" or session_status != LoginSessionStatus.ACTIVE:
            return (
                "SESSION_INVALID",
                "로그인 세션이 종료되었거나 유효하지 않습니다.",
                None,
                None,
            )

        access_token = create_access_token(
            subject=usr_id,
            chnl_cd=chnl_cd,
            claims=(
                {"lginGuid": payload["lginGuid"]}
                if payload.get("lginGuid")
                else {}
            ),
        )

        return "OK", "SUCCESS", access_token, refresh_token

    # =====================================================
    # LOGOUT (single)
    # =====================================================
    @staticmethod
    def logout(
        *,
        db: Session,
        refresh_token: str,
    ) -> tuple[str, str]:

        payload = decode_refresh_token(refresh_token)
        if payload is None:
            return "INVALID_TOKEN", "유효하지 않은 토큰"

        try:
            lgin_guid = payload.get("lginGuid")
            chnl_cd = payload.get("chnlCd")

            if lgin_guid and chnl_cd:
                db.execute(
                    text("""
                        EXEC dbo.SP_SYS_LGIN_UPDATE
                             @CHNL_CD   = :chnl_cd,
                             @LGIN_GUID = :lgin_guid
                    """),
                    {
                        "chnl_cd": chnl_cd,
                        "lgin_guid": lgin_guid,
                    },
                )

            sql = text("""
                UPDATE TB_SYS_REFRESH_TOKEN
                SET REVOKED_YN = 'Y'
                WHERE REFRESH_TOKEN = :refresh_token
            """)

            db.execute(sql, {"refresh_token": refresh_token})
            db.commit()

        except Exception:
            db.rollback()
            raise

        return "OK", "로그아웃 완료"

    # =====================================================
    # LOGOUT ALL
    # =====================================================
    @staticmethod
    def logout_all_by_access(
        *,
        db: Session,
        access_token: str,
    ) -> tuple[str, str]:

        payload = decode_access_token(access_token)
        if payload is None:
            return "INVALID_ACCESS", "유효하지 않은 access token"

        sql = text("""
            UPDATE TB_SYS_REFRESH_TOKEN
            SET REVOKED_YN = 'Y'
            WHERE CHNL_CD = :chnl_cd
            AND USR_ID  = :usr_id
        """)

        db.execute(sql, {
            "chnl_cd": payload["chnlCd"],
            "usr_id": payload["sub"],
        })

        return "OK", "전체 로그아웃 완료"

    # =====================================================
    # REFRESH TOKEN UPSERT
    # =====================================================
    @staticmethod
    def _upsert_refresh_token(
    *,
    db: Session,
    chnl_cd: str,
    usr_id: str,
    refresh_token: str,
    expires_at,
):
    # 기존 토큰 무효화
        db.execute(
        text("""
        UPDATE TB_SYS_REFRESH_TOKEN
        SET REVOKED_YN = 'Y'
        WHERE CHNL_CD = :chnl_cd
        AND USR_ID  = :usr_id
        AND REVOKED_YN = 'N'
        """),
        {
            "chnl_cd": chnl_cd,
            "usr_id": usr_id,
        }
    )

    # 신규 refresh token 저장
        db.execute(
        text("""
        INSERT INTO TB_SYS_REFRESH_TOKEN
            (CHNL_CD, USR_ID, REFRESH_TOKEN, ISSUED_AT, EXPIRES_AT, REVOKED_YN)
        VALUES
            (:chnl_cd, :usr_id, :refresh_token, GETDATE(), :expires_at, 'N')
        """),
        {
            "chnl_cd": chnl_cd,
            "usr_id": usr_id,
            "refresh_token": refresh_token,
            "expires_at": expires_at,
        }
    )

        db.commit()
