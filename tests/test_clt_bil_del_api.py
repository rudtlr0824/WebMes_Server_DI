from decimal import Decimal
from types import SimpleNamespace
import unittest

from fastapi.testclient import TestClient
import pyodbc

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.main import app


class FakeDb:
    def __init__(self):
        self.calls = []
        self.commits = 0
        self.rollbacks = 0
        self.closed = False
        self.error = None
        self.deferred_error = None
        self.commit_error = None
        self.columns = ["RTN_CD", "CHNL_CD", "AREA_CD", "CLT_BIL_NO", "CLT_CO_CD", "CLT_AMT", "MST_DEL_CNT", "DTL_DEL_CNT", "DEL_USR_ID"]
        self.description = [(name,) for name in self.columns]
        self.row = ("OK", "C250915-SY", "100", "AP261019-0001", "PRS-C001", Decimal("999999999999999.999"), 1, 3, "SY")

    def connection(self):
        return SimpleNamespace(connection=SimpleNamespace(cursor=lambda: self))

    def execute(self, sql, params):
        self.calls.append((sql, params))
        if self.error:
            raise self.error

    def fetchone(self):
        return self.row

    def nextset(self):
        if self.deferred_error:
            raise self.deferred_error
        if self.description is None:
            self.description = [(name,) for name in self.columns]
            return True
        return False

    def close(self):
        self.closed = True

    def commit(self):
        if self.commit_error:
            raise self.commit_error
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class CltBilDelApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {"chnlCd": "C250915-SY", "usrId": "SY"}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = "/sal/clt/bil/delete"
        self.payload = {"areaCd": "100", "cltBilNo": "AP261019-0001"}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def request(self, payload=None):
        return self.client.request("DELETE", self.url, json=self.payload if payload is None else payload)

    def test_success_all_fields_precision_single_procedure_and_commit(self):
        response = self.request()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "rtnCd": "OK", "chnlCd": "C250915-SY", "areaCd": "100", "cltBilNo": "AP261019-0001",
            "cltCoCd": "PRS-C001", "cltAmt": "999999999999999.999", "mstDelCnt": 1,
            "dtlDelCnt": 3, "delUsrId": "SY",
        })
        self.assertEqual(len(self.db.calls), 1)
        sql, params = self.db.calls[0]
        self.assertIn("EXEC dbo.SP_SAL_CLT_BIL_DELETE", sql)
        self.assertEqual(params, ("C250915-SY", "100", "AP261019-0001", "SY"))
        self.assertEqual(sql.count("?"), 4)
        for forbidden in ["TB_SL_CLT_BIL", "TB_SYS_NO_FMT", "FF_NO_FMT"]:
            self.assertNotIn(forbidden, sql)
        self.assertEqual((self.db.commits, self.db.rollbacks), (1, 0))
        self.assertTrue(self.db.closed)

    def test_required_fields_and_limits_prevent_execution(self):
        for field in self.payload:
            for value in [None, "", " ", "x" * 21]:
                with self.subTest(field=field, value=value):
                    self.assertEqual(self.request({**self.payload, field: value}).status_code, 422)
            body = dict(self.payload)
            del body[field]
            self.assertEqual(self.request(body).status_code, 422)
        self.assertEqual(self.request({}).status_code, 422)
        self.assertEqual(self.client.request("DELETE", self.url).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_extra_identity_amount_and_details_are_rejected(self):
        for field, value in [("chnlCd", "spoofed"), ("usrId", "spoofed"), ("cltAmt", 1), ("details", [])]:
            self.assertEqual(self.request({**self.payload, field: value}).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_login_identity_and_bound_target_are_used(self):
        self.user = {"chnlCd": "other-channel", "usrId": "other-user"}
        response = self.client.request("DELETE", self.url, params={"chnlCd": "spoofed", "usrId": "spoofed"},
                                       json={"areaCd": " 200 ", "cltBilNo": " x';-- "})
        self.assertEqual(response.status_code, 200)
        sql, params = self.db.calls[0]
        self.assertEqual(params, ("other-channel", "200", "x';--", "other-user"))
        self.assertNotIn("x';--", sql)

    def test_authentication_and_missing_identity(self):
        for user in [{}, {"chnlCd": "C"}, {"usrId": "U"}]:
            self.user = user
            self.assertEqual(self.request().status_code, 401)
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.request().status_code, (401, 403))
        self.assertEqual(self.db.calls, [])

    def test_business_errors_roll_back_without_retry(self):
        for message in ["Collection master not found.", "영업지역이 일치하지 않습니다.", "삭제 잠금을 획득하지 못했습니다."]:
            self.db = FakeDb()
            self.db.error = pyodbc.Error("42000", f"[SQL Server]{message} (50001)")
            response = self.request()
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json(), {"detail": message})
            self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))
            self.assertEqual(len(self.db.calls), 1)
            self.assertTrue(self.db.closed)

    def test_system_deferred_and_commit_errors_roll_back(self):
        for field in ["error", "deferred_error", "commit_error"]:
            with self.subTest(field=field):
                self.db = FakeDb()
                setattr(self.db, field, pyodbc.Error("08001", "server=private; driver=internal"))
                response = self.request()
                self.assertEqual(response.status_code, 500)
                self.assertNotIn("private", response.text)
                self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))
                self.assertEqual(len(self.db.calls), 1)
                self.assertTrue(self.db.closed)

    def test_empty_failed_or_malformed_results_are_not_success(self):
        for row in [None, ("ERR", *self.db.row[1:]), ("OK", "C", "100", None, "CO", Decimal("1"), 1, 2, "SY")]:
            self.db = FakeDb()
            self.db.row = row
            self.assertEqual(self.request().status_code, 500)
            self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))

    def test_row_count_messages_and_zero_details(self):
        self.db.description = None
        row = list(self.db.row)
        row[7] = 0
        self.db.row = tuple(row)
        response = self.request()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["dtlDelCnt"], 0)
        self.assertEqual(self.db.commits, 1)

    def test_openapi_and_existing_collection_routes(self):
        schema = app.openapi()
        operation = schema["paths"][self.url]["delete"]
        self.assertEqual(operation["tags"], ["SAL - 수금관리"])
        self.assertEqual(operation["summary"], "Delete Collection")
        self.assertTrue(operation["security"])
        self.assertTrue(operation["requestBody"]["required"])
        self.assertNotIn("parameters", operation)
        self.assertEqual(set(schema["components"]["schemas"]["CltBilDelReq"]["properties"]), {"areaCd", "cltBilNo"})
        self.assertEqual(len(schema["components"]["schemas"]["CltBilDelRes"]["properties"]), 9)
        for path, method in [("/sal/clt/bil/mst/list", "get"), ("/sal/clt/bil/list", "get"),
                             ("/sal/clt/bil/detail/{cltBilNo}", "get"), ("/sal/clt/bil/insert", "post"), ("/sal/clt/bil/update", "put")]:
            self.assertIn(method, schema["paths"][path])
        self.assertEqual(sum(route.path == self.url and "DELETE" in getattr(route, "methods", set()) for route in app.routes), 1)


if __name__ == "__main__":
    unittest.main()
