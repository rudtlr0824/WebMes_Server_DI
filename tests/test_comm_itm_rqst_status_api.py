from copy import deepcopy
from decimal import Decimal
from types import SimpleNamespace
import unittest

import pyodbc
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from app.schemas.inaud.comm_itm_rqst_status_schema import STATUS_EXAMPLE, CommItmRqstStatusResponse

URL = "/comm/item/request/status"


def sql_row(**changes):
    data = deepcopy(STATUS_EXAMPLE["data"][0])
    data.update(changes)
    for field in ("rqstItmQty", "inaudQty", "rmnQty"):
        data[field] = Decimal(data[field])
    return {"".join("_" + c if c.isupper() else c for c in key).upper(): value for key, value in data.items()}


class Cursor:
    def __init__(self):
        self.rows = []
        self.description = None
        self.calls = []
        self.error = None
        self.late_error = False
        self.count_message = False
        self.closed = False

    def execute(self, sql, params):
        self.calls.append((sql, params))
        if self.error:
            raise self.error
        self.columns = list(self.rows[0]) if self.rows else ["RN"]
        self.description = None if self.count_message else [(key,) for key in self.columns]

    def fetchall(self):
        return [tuple(row[key] for key in self.columns) for row in self.rows]

    def nextset(self):
        if self.description is None and self.count_message:
            self.description = [(key,) for key in self.columns]
            return True
        if self.late_error:
            raise pyodbc.Error("42000", "private driver system error")
        return False

    def close(self):
        self.closed = True


class Db:
    def __init__(self):
        self.cur = Cursor()
        self.connections = 0

    def connection(self):
        self.connections += 1
        return SimpleNamespace(connection=SimpleNamespace(cursor=lambda: self.cur))

    def commit(self):
        raise AssertionError("Read-only API must not commit")

    def rollback(self):
        raise AssertionError("Session lifecycle owns read cleanup")


class RequestStatusTests(unittest.TestCase):
    def setUp(self):
        self.db = Db()
        self.user = {"chnlCd": "C250915-SY", "usrId": "SY"}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_all_and_one_sided_period_binding_and_channel(self):
        for query, expected in [({}, (None, None)), ({"fmDt": "2026-10-01"}, ("2026-10-01", None)),
                                ({"toDt": "2026-10-31"}, (None, "2026-10-31")),
                                ({"fmDt": "2026-10-01", "toDt": "2026-10-31", "chnlCd": "FORGED"}, ("2026-10-01", "2026-10-31")),
                                ({"toDt": "9999-12-31"}, (None, "9999-12-31"))]:
            response = self.client.get(URL, params=query)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json(), {"rtnCd": "OK", "rtnMsg": "조회 성공", "data": []})
            sql, params = self.db.cur.calls[-1]
            self.assertIn("EXEC dbo.SP_COMM_ITM_RQST_STATUS_LIST", sql)
            self.assertEqual(params, ("C250915-SY", *expected))
            self.assertEqual(sql.count("?"), 3)
        self.assertTrue(self.db.cur.closed)

    def test_unissued_and_nullable_strings_preserved(self):
        self.db.cur.rows = [sql_row(insrlNo=None, insrlSeq=None, inaudQty="0.00000", rmnQty="15.0000000000000",
                                   itmGrpNm=None, itmNm=None, itmSzNm=None, rqstItmRsn=None, rqstItmRmk=None)]
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200, response.text)
        row = response.json()["data"][0]
        self.assertIsNone(row["insrlNo"])
        self.assertIsNone(row["insrlSeq"])
        self.assertIsNone(row["itmGrpNm"])
        self.assertIsNone(row["rqstItmRmk"])
        self.assertEqual(row["inaudQty"], "0.00000")
        self.assertEqual(row["rmnQty"], "15.0000000000000")

    def test_single_and_multiple_rounds_plus_unissued_item(self):
        rows = [sql_row(inaudQty="3.00000", rmnQty="7.0000000000001"),
                sql_row(rn=2, insrlNo="O261101-0002", inaudQty="5.00000", rmnQty="7.0000000000001"),
                sql_row(rn=3, rqstItmSeq=2, insrlNo=None, insrlSeq=None, rqstItmQty="5.0000000000000", inaudQty="0.00000", rmnQty="5.0000000000000")]
        for data in [rows[:1], rows]:
            self.db.cur.rows = data
            response = self.client.get(URL, params={"fmDt": "2026-10-29", "toDt": "2026-10-29"})
            self.assertEqual(response.status_code, 200, response.text)
            actual = response.json()["data"]
            self.assertEqual(len(actual), len(data))
            self.assertEqual(actual[0]["inaudQty"], "3.00000")
            self.assertEqual(actual[0]["rmnQty"], "7.0000000000001")
            self.assertEqual(actual[0]["itmGrpNm"], "제품")
            self.assertEqual(actual[0]["rqstItmRsn"], "생산 테스트")
            self.assertEqual(actual[0]["rqstDeptId"], "61230")
            self.assertEqual(actual[0]["rqstUsrId"], "SY")
            self.assertEqual(actual[0]["rqstItmRmk"], "청구 비고 예시")
            if len(data) > 1:
                self.assertEqual(actual[1]["rmnQty"], actual[0]["rmnQty"])
                self.assertIsNone(actual[2]["insrlNo"])

    def test_invalid_dates_before_database(self):
        for query, expected in [({"fmDt": "2026-10-31", "toDt": "2026-10-01"}, 400),
                                ({"fmDt": "bad"}, 422), ({"toDt": "2026-02-30"}, 422)]:
            self.assertEqual(self.client.get(URL, params=query).status_code, expected)
        self.assertEqual(self.db.connections, 0)

    def test_missing_channel_and_bearer(self):
        for channel in [None, "", " ", "x" * 51, 123]:
            self.user["chnlCd"] = channel
            self.assertEqual(self.client.get(URL).status_code, 401)
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get(URL).status_code, (401, 403))
        self.assertEqual(self.db.connections, 0)

    def test_business_error_and_system_sanitization(self):
        self.db.cur.error = pyodbc.Error("42000", "[SQL Server]청구일자 조회기간 오류입니다. (50000)")
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "청구일자 조회기간 오류입니다.")
        self.db.cur.error = pyodbc.Error("08001", "server=private; password=secret")
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("secret", response.text)
        self.assertTrue(self.db.cur.closed)

    def test_row_count_and_deferred_error(self):
        self.db.cur.count_message = True
        self.db.cur.rows = [sql_row()]
        self.assertEqual(self.client.get(URL).status_code, 200)
        self.db.cur.count_message = False
        self.db.cur.late_error = True
        self.assertEqual(self.client.get(URL).status_code, 500)

    def test_swagger_exactly_one_readonly_route(self):
        schema = self.client.get("/openapi.json").json()
        self.assertEqual(set(schema["paths"][URL]), {"get"})
        operation = schema["paths"][URL]["get"]
        self.assertEqual(operation["tags"], ["COMM - 자재청구 현황"])
        self.assertTrue(operation["security"])
        self.assertEqual([p["name"] for p in operation["parameters"]], ["fmDt", "toDt"])
        response = operation["responses"]["200"]["content"]["application/json"]
        CommItmRqstStatusResponse.model_validate(response["example"])
        self.assertEqual(len([r for r in app.routes if getattr(r, "path", None) == URL]), 1)


if __name__ == "__main__":
    unittest.main()
