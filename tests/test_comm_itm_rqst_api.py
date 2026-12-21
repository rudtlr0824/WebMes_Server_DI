from copy import deepcopy
from decimal import Decimal
from types import SimpleNamespace
import unittest

import pyodbc
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.main import app

BASE = "/comm/item/request"
MASTER = {"rqstDt": "2026-10-29", "rqstDeptId": "61230", "rqstUsrId": "OTHER"}
ITEM = {"rqstItmCd": "PRD-PRS-001", "rqstItmQty": "15.0000000000001", "rqstItmRsn": "테스트", "rqstItmRmk": None}


class Cursor:
    def __init__(self):
        self.description = None
        self.calls = []
        self.rows = []
        self.fail_on = None
        self.bad_result = False
        self.deferred_error = False
        self.sequence = 0
        self.closed = False
        self.list_rows = []
        self.row_count_message = False

    def execute(self, sql, params=()):
        self.description = None
        if sql.startswith("IF @@TRANCOUNT"):
            self.calls.append((sql, params))
            return
        self.calls.append((sql, params))
        if self.fail_on and self.fail_on in sql:
            raise pyodbc.Error("42000", "[SQL Server]이미 불출된 품목은 수정할 수 없습니다. (50000)")
        if "_LIST" in sql:
            self.description = [(key,) for key in self.list_rows[0]] if self.list_rows else [("RN",)]
            self.rows = [tuple(row.values()) for row in self.list_rows]
            return
        values = {"RTN_CD": "FAIL" if self.bad_result else "OK", "RTN_MSG": "완료", "RQST_ITM_NO": "DO261029-0009" if "@RQST_ITM_NO" not in sql else params[1]}
        if "_DTL_" in sql:
            self.sequence += 1
            values["RQST_ITM_SEQ"] = params[2] if "@RQST_ITM_SEQ" in sql else self.sequence
        elif "_DELETE" in sql:
            values["DEL_DTL_CNT"] = 2
        self.description = [(key,) for key in values]
        self.rows = [tuple(values.values())]
        if self.row_count_message:
            self.pending_description = self.description
            self.description = None

    def fetchall(self):
        return self.rows

    def nextset(self):
        if self.row_count_message and self.description is None and hasattr(self, "pending_description"):
            self.description = self.pending_description
            del self.pending_description
            return True
        if self.deferred_error and self.description is not None:
            raise pyodbc.Error("42000", "deferred database error")
        return False

    def close(self):
        self.closed = True


class Db:
    def __init__(self):
        self.cur = Cursor()
        self.commits = self.rollbacks = 0
        self.commit_error = False
        self.connections = 0

    def connection(self):
        self.connections += 1
        return SimpleNamespace(connection=SimpleNamespace(cursor=lambda: self.cur))

    def commit(self):
        if self.commit_error:
            raise RuntimeError("commit failed")
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class CommRequestTests(unittest.TestCase):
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

    def test_all_crud_bindings(self):
        number = "DO261029-0009"
        for method, path, payload, query, suffix, count in [
            ("post", "", MASTER, None, "INSERT", 5),
            ("post", "/detail", {**ITEM, "rqstItmNo": number}, None, "DTL_INSERT", 7),
            ("put", "", {**MASTER, "rqstItmNo": number}, None, "UPDATE", 6),
            ("put", "/detail", {**ITEM, "rqstItmNo": number, "rqstItmSeq": 2}, None, "DTL_UPDATE", 8),
            ("delete", "/detail", None, {"rqstItmNo": number, "rqstItmSeq": 2}, "DTL_DELETE", 3),
            ("delete", "", None, {"rqstItmNo": number}, "DELETE", 2),
        ]:
            with self.subTest(suffix=suffix):
                response = self.client.request(method, BASE + path, json=payload, params=query)
                self.assertEqual(response.status_code, 200, response.text)
                sql, params = self.db.cur.calls[-1]
                self.assertIn("EXEC dbo.SP_COMM_ITM_RQST_" + suffix + " ", sql)
                self.assertEqual(sql.count("?"), count)
                self.assertEqual(params[0], self.user["chnlCd"])
                if method != "delete":
                    self.assertEqual(params[-1], "SY")
                if "@RQST_ITM_QTY" in sql:
                    self.assertIn(Decimal(ITEM["rqstItmQty"]), params)
        self.assertEqual((self.db.commits, self.db.rollbacks), (6, 0))

    def test_batch_new_uses_returned_number_and_sequences(self):
        response = self.client.post(BASE + "/batch", json={**MASTER, "rqstItmNo": None, "insertItems": [ITEM, ITEM]})
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        self.assertEqual([i["rqstItmSeq"] for i in data["insertedItems"]], [1, 2])
        self.assertEqual(self.db.cur.calls[2][1][1], data["rqstItmNo"])
        self.assertEqual((self.db.connections, self.db.commits, self.db.rollbacks), (1, 1, 0))
        self.assertTrue(self.db.cur.calls[0][0].startswith("IF @@TRANCOUNT"))

    def test_batch_order_and_untouched_rows(self):
        response = self.client.post(BASE + "/batch", json={**MASTER, "rqstItmNo": "N", "insertItems": [ITEM], "updateItems": [{**ITEM, "rqstItmSeq": 3}], "deleteItems": [{"rqstItmSeq": 2}]})
        self.assertEqual(response.status_code, 200, response.text)
        calls = self.db.cur.calls[1:]
        for call, suffix in zip(calls, ["UPDATE", "DTL_DELETE", "DTL_UPDATE", "DTL_INSERT"]):
            self.assertIn("SP_COMM_ITM_RQST_" + suffix + " ", call[0])
        self.assertEqual(len(calls), 4)
        self.assertEqual(self.db.commits, 1)

    def test_existing_empty_batch_updates_master(self):
        response = self.client.post(BASE + "/batch", json={**MASTER, "rqstItmNo": "N"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(len(self.db.cur.calls), 2)

    def test_batch_error_rolls_back_master_and_stops(self):
        self.db.cur.fail_on = "DTL_UPDATE"
        response = self.client.post(BASE + "/batch", json={**MASTER, "rqstItmNo": "N", "updateItems": [{**ITEM, "rqstItmSeq": 1}], "insertItems": [ITEM]})
        self.assertEqual(response.status_code, 400, response.text)
        self.assertIn("불출", response.json()["detail"])
        self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))
        self.assertFalse(any("DTL_INSERT" in c[0] for c in self.db.cur.calls))

    def test_invalid_batches_do_not_connect(self):
        for changes in [
            {}, {"insertItems": []}, {"insertItems": [ITEM], "deleteItems": [{"rqstItmSeq": 1}]},
            {"rqstItmNo": "N", "updateItems": [{**ITEM, "rqstItmSeq": 1}], "deleteItems": [{"rqstItmSeq": 1}]},
            {"rqstItmNo": "N", "deleteItems": [{"rqstItmSeq": 1}, {"rqstItmSeq": 1}]},
            {"rqstItmNo": "N", "updateItems": [{**ITEM, "rqstItmSeq": 1}, {**ITEM, "rqstItmSeq": 1}]},
        ]:
            with self.subTest(changes=changes):
                self.assertEqual(self.client.post(BASE + "/batch", json={**MASTER, **changes}).status_code, 422)
        self.assertEqual(self.db.connections, 0)

    def test_invalid_detail_values(self):
        for quantity in [0, -1, "NaN", "Infinity", "1000000000000", "0.00000000000001"]:
            with self.subTest(quantity=quantity):
                self.assertEqual(self.client.post(BASE + "/detail", json={**ITEM, "rqstItmNo": "N", "rqstItmQty": quantity}).status_code, 422)
        for field, value in [("rqstItmCd", " "), ("rqstItmRsn", "x" * 501), ("rqstItmNo", "x" * 51)]:
            self.assertEqual(self.client.post(BASE + "/detail", json={**ITEM, "rqstItmNo": "N", field: value}).status_code, 422)
        for sequence in [0, 1000, 1.5, True]:
            self.assertEqual(self.client.put(BASE + "/detail", json={**ITEM, "rqstItmNo": "N", "rqstItmSeq": sequence}).status_code, 422)
        self.assertEqual(self.db.connections, 0)

    def test_identity_injection_forbidden(self):
        for field in ["chnlCd", "loginUsrId", "creUsrId", "updUsrId", "rqstOutQty", "rqstItmNo"]:
            self.assertEqual(self.client.post(BASE, json={**MASTER, field: "forged"}).status_code, 422)
        self.assertEqual(self.client.post(BASE + "/detail", json={**ITEM, "rqstItmNo": "N", "rqstOutQty": 0}).status_code, 422)
        self.assertEqual(self.db.connections, 0)

    def test_missing_identity_and_real_bearer_requirement(self):
        for user in [{}, {"chnlCd": "C", "usrId": None}, {"chnlCd": "C", "usrId": "x" * 21}]:
            self.user.clear()
            self.user.update(user)
            self.assertEqual(self.client.get(BASE).status_code, 401)
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get(BASE).status_code, (401, 403))
        self.assertEqual(self.db.connections, 0)

    def test_dates_and_empty_lists(self):
        self.assertEqual(self.client.get(BASE, params={"fmDt": "2026-10-29", "toDt": "2026-10-01"}).status_code, 400)
        self.assertEqual(self.client.get(BASE, params={"toDt": "9999-12-31"}).status_code, 400)
        self.assertEqual(self.client.get(BASE, params={"fmDt": "bad"}).status_code, 422)
        response = self.client.get(BASE, params={"fmDt": "2026-10-01", "search": " A "})
        self.assertEqual(response.json()["data"], [])
        self.assertEqual(self.db.cur.calls[-1][1], ("C250915-SY", "2026-10-01", None, "A"))
        self.assertEqual(self.client.get(BASE + "/detail", params={"rqstItmNo": "N"}).json()["data"], [])
        self.assertEqual(self.db.commits, 0)

    def test_bad_result_and_deferred_errors_rollback(self):
        for attribute in ["bad_result", "deferred_error"]:
            setattr(self.db.cur, attribute, True)
            self.assertEqual(self.client.post(BASE, json=MASTER).status_code, 500)
            setattr(self.db.cur, attribute, False)
        self.assertEqual((self.db.commits, self.db.rollbacks), (0, 2))

    def test_row_count_messages(self):
        self.db.cur.row_count_message = True
        self.assertEqual(self.client.post(BASE, json=MASTER).status_code, 200)

    def test_commit_failure_rolls_back(self):
        self.db.commit_error = True
        self.assertEqual(self.client.post(BASE, json=MASTER).status_code, 500)
        self.assertEqual(self.db.rollbacks, 1)

    def test_sql_errors_all_mutations(self):
        for method, path, payload, query, suffix in [
            ("put", "", {**MASTER, "rqstItmNo": "missing"}, None, "UPDATE"),
            ("put", "/detail", {**ITEM, "rqstItmNo": "N", "rqstItmSeq": 1}, None, "DTL_UPDATE"),
            ("delete", "/detail", None, {"rqstItmNo": "N", "rqstItmSeq": 1}, "DTL_DELETE"),
            ("delete", "", None, {"rqstItmNo": "N"}, "DELETE"),
        ]:
            self.db.cur.fail_on = "RQST_" + suffix
            self.assertEqual(self.client.request(method, BASE + path, json=payload, params=query).status_code, 400)
        self.assertEqual(self.db.commits, 0)

    def test_cross_channel_rows_rejected(self):
        self.db.cur.list_rows = [{"CHNL_CD": "OTHER"}]
        self.assertEqual(self.client.get(BASE).status_code, 500)

    def test_openapi_has_nine_unique_operations(self):
        paths = app.openapi()["paths"]
        operations = [v for k, path in paths.items() if k in {BASE, BASE + "/detail", BASE + "/batch"} for method, v in path.items() if method in ("get", "post", "put", "delete")]
        self.assertEqual(len(operations), 9)
        self.assertEqual(len({operation["operationId"] for operation in operations}), 9)
        for operation in operations:
            self.assertTrue(operation["security"])


if __name__ == "__main__":
    unittest.main()
