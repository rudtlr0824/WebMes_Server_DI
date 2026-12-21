from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from fastapi import HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials
from jose import jwt

from app.core.dependencies import get_current_user
from app.core.security import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    create_refresh_token,
)
from app.routers.auth.auth_router import refresh as refresh_endpoint
from app.schemas.auth.auth_schema import RefreshRequest
from app.services.auth.auth_service import AuthService
from app.services.auth.login_session_service import (
    LoginSessionService,
    LoginSessionStatus,
)


class FakeResult:
    def __init__(self, *, one=None, all_rows=None):
        self._one = one
        self._all_rows = all_rows or []

    def fetchone(self):
        return self._one

    def fetchall(self):
        return self._all_rows


class ScriptedDb:
    def __init__(self, *results):
        self.results = list(results)
        self.params = []

    def execute(self, _sql, params):
        self.params.append(params)
        return self.results.pop(0)


def credentials(token):
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


class AccessTokenSessionTests(unittest.TestCase):
    def setUp(self):
        self.token = create_access_token(
            subject="user-a",
            chnl_cd="channel-a",
            claims={"lginGuid": "session-a", "grpId": "group-a"},
        )

    @patch.object(LoginSessionService, "get_status", return_value=LoginSessionStatus.ACTIVE)
    def test_active_session_can_call_api(self, get_status):
        current_user = get_current_user(credentials=credentials(self.token), db=object())

        self.assertEqual(current_user["usrId"], "user-a")
        self.assertEqual(current_user["chnlCd"], "channel-a")
        self.assertEqual(get_status.call_args.kwargs["payload"]["lginGuid"], "session-a")

    @patch.object(LoginSessionService, "get_status", return_value=LoginSessionStatus.REPLACED)
    def test_previous_access_token_is_rejected_after_relogin(self, _get_status):
        with self.assertRaises(HTTPException) as raised:
            get_current_user(credentials=credentials(self.token), db=object())

        self.assertEqual(raised.exception.status_code, 401)
        self.assertEqual(raised.exception.detail["rtnCd"], "SESSION_REPLACED")

    @patch.object(LoginSessionService, "get_status", return_value=LoginSessionStatus.ENDED)
    def test_logged_out_access_token_is_rejected(self, _get_status):
        with self.assertRaises(HTTPException) as raised:
            get_current_user(credentials=credentials(self.token), db=object())

        self.assertEqual(raised.exception.status_code, 401)
        self.assertEqual(raised.exception.detail["rtnCd"], "SESSION_INVALID")

    def test_expired_access_token_is_rejected(self):
        token = jwt.encode(
            {
                "sub": "user-a",
                "chnlCd": "channel-a",
                "lginGuid": "session-a",
                "type": "access",
                "exp": datetime.now(timezone.utc) - timedelta(seconds=1),
            },
            SECRET_KEY,
            algorithm=ALGORITHM,
        )

        with self.assertRaises(HTTPException) as raised:
            get_current_user(credentials=credentials(token), db=object())

        self.assertEqual(raised.exception.status_code, 401)


class LoginSessionServiceTests(unittest.TestCase):
    def test_matching_active_refresh_token_is_active(self):
        refresh_token, _ = create_refresh_token(
            subject="user-a",
            chnl_cd="channel-a",
            claims={"lginGuid": "session-a"},
        )
        db = ScriptedDb(
            FakeResult(one=SimpleNamespace(LGIN_END_DT=None)),
            FakeResult(all_rows=[SimpleNamespace(REFRESH_TOKEN=refresh_token)]),
        )

        result = LoginSessionService.get_status(
            db=db,
            payload={
                "sub": "user-a",
                "chnlCd": "channel-a",
                "lginGuid": "session-a",
            },
        )

        self.assertEqual(result, LoginSessionStatus.ACTIVE)
        self.assertEqual(db.params[1]["usr_id"], "user-a")
        self.assertEqual(db.params[1]["chnl_cd"], "channel-a")

    def test_different_active_guid_is_replaced(self):
        new_refresh_token, _ = create_refresh_token(
            subject="user-a",
            chnl_cd="channel-a",
            claims={"lginGuid": "session-new"},
        )
        db = ScriptedDb(
            FakeResult(one=SimpleNamespace(LGIN_END_DT=None)),
            FakeResult(all_rows=[SimpleNamespace(REFRESH_TOKEN=new_refresh_token)]),
        )

        result = LoginSessionService.get_status(
            db=db,
            payload={
                "sub": "user-a",
                "chnlCd": "channel-a",
                "lginGuid": "session-old",
            },
        )

        self.assertEqual(result, LoginSessionStatus.REPLACED)


class RefreshTokenTests(unittest.TestCase):
    @patch.object(LoginSessionService, "get_status", return_value=LoginSessionStatus.ACTIVE)
    def test_valid_refresh_succeeds(self, _get_status):
        refresh_token, _ = create_refresh_token(
            subject="user-a",
            chnl_cd="channel-a",
            claims={"lginGuid": "session-a"},
        )
        db = ScriptedDb(
            FakeResult(
                one=SimpleNamespace(
                    EXPIRES_AT=datetime.now() + timedelta(days=1),
                    REVOKED_YN="N",
                )
            )
        )

        rtn_cd, _, access_token, returned_refresh = AuthService.refresh(
            db=db,
            refresh_token=refresh_token,
        )

        self.assertEqual(rtn_cd, "OK")
        self.assertIsNotNone(access_token)
        self.assertEqual(returned_refresh, refresh_token)

    @patch.object(LoginSessionService, "get_status", return_value=LoginSessionStatus.REPLACED)
    def test_previous_refresh_is_rejected_after_relogin(self, _get_status):
        refresh_token, _ = create_refresh_token(
            subject="user-a",
            chnl_cd="channel-a",
            claims={"lginGuid": "session-old"},
        )
        db = ScriptedDb(
            FakeResult(
                one=SimpleNamespace(
                    EXPIRES_AT=datetime.now() + timedelta(days=1),
                    REVOKED_YN="Y",
                )
            )
        )

        result = AuthService.refresh(db=db, refresh_token=refresh_token)

        self.assertEqual(result[0], "SESSION_REPLACED")
        self.assertIsNone(result[2])

    @patch.object(LoginSessionService, "get_status", return_value=LoginSessionStatus.ENDED)
    def test_logged_out_refresh_is_rejected(self, _get_status):
        refresh_token, _ = create_refresh_token(
            subject="user-a",
            chnl_cd="channel-a",
            claims={"lginGuid": "session-a"},
        )
        db = ScriptedDb(
            FakeResult(
                one=SimpleNamespace(
                    EXPIRES_AT=datetime.now() + timedelta(days=1),
                    REVOKED_YN="Y",
                )
            )
        )

        result = AuthService.refresh(db=db, refresh_token=refresh_token)

        self.assertEqual(result[0], "SESSION_INVALID")

    def test_invalid_refresh_endpoint_returns_http_401(self):
        response = Response()
        with patch.object(
            AuthService,
            "refresh",
            return_value=("INVALID_TOKEN", "유효하지 않은 refresh token", None, None),
        ):
            body = refresh_endpoint(
                payload=RefreshRequest(refreshToken="invalid"),
                response=response,
                db=object(),
            )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(body.rtnCd, "INVALID_TOKEN")
        self.assertIsNone(body.accessToken)

    def test_valid_refresh_endpoint_keeps_http_200(self):
        response = Response()
        with patch.object(
            AuthService,
            "refresh",
            return_value=("OK", "SUCCESS", "access", "refresh"),
        ):
            body = refresh_endpoint(
                payload=RefreshRequest(refreshToken="refresh"),
                response=response,
                db=object(),
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(body.rtnCd, "OK")


if __name__ == "__main__":
    unittest.main()
