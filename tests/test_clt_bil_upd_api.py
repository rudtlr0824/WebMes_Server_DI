from copy import deepcopy
from decimal import Decimal
from types import SimpleNamespace
import unittest

from fastapi.testclient import TestClient
import pyodbc

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from app.schemas.sal.clt_bil_upd_schema import CltBilUpdReq


class FakeCursor:
    def __init__(self):
        self.columns = ["RTN_CD", "CLT_BIL_NO", "CHNL_CD", "AREA_CD", "CLT_CO_CD", "CLT_AMT", "DTL_CNT", "INS_CNT", "UPD_CNT", "DEL_CNT"]
        self.description = [(name,) for name in self.columns]
        self.row = ("OK", "AP261019-0001", "C250915-SY", "100", "PRS-C001", Decimal("4000000.123"), 2, 0, 2, 0)
        self.calls = []
        self.error = None
        self.closed = False
        self.deferred_error = None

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


class FakeDb:
    def __init__(self):
        self.cur = FakeCursor()
        self.commits = 0
        self.rollbacks = 0
        self.commit_error = None

    def connection(self):
        return SimpleNamespace(connection=SimpleNamespace(cursor=lambda: self.cur))

    def commit(self):
        if self.commit_error:
            raise self.commit_error
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class CltBilUpdApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {"chnlCd": "C250915-SY", "usrId": "SY"}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = "/sal/clt/bil/update"
        self.payload = deepcopy(CltBilUpdReq.model_config["json_schema_extra"]["example"])

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_success_mapping_json_precision_and_commit(self):
        import json
        self.payload["details"][0]["cltAmt"] = "999999999999999.999"
        self.payload.update(cltCd="CASH", bankAcctCd="BANK-1", bankAcctNm="계좌")
        response = self.client.put(self.url, json=self.payload)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {
            "cltBilCd": None, "cltDcRt": None, "cltDcAmt": "0", "settleAmt": None, "lossFlg": None,
            "rtnCd": "OK", "cltBilNo": "AP261019-0001", "chnlCd": "C250915-SY",
            "areaCd": "100", "cltCoCd": "PRS-C001", "cltAmt": "4000000.123", "dtlCnt": 2, "insCnt": 0, "updCnt": 2, "delCnt": 0,
        })
        sql, params = self.db.cur.calls[0]
        self.assertIn("EXEC dbo.SP_SAL_CLT_BIL_UPDATE", sql)
        self.assertEqual(sql.count("?"), 14)
        self.assertEqual(params[:2], ("C250915-SY", "100"))
        self.assertEqual(params[3].isoformat(), "2026-10-19")
        self.assertEqual(params[2], "AP261019-0001")
        self.assertEqual(params[5:11], ("SY", "CASH", "BANK-1", "계좌", "SY", "세림오토모텍 10월 수금 수정"))
        self.assertEqual(json.loads(params[4]), [
            {**detail, "cltAmt": str(detail["cltAmt"])} for detail in self.payload["details"]
        ])
        self.assertEqual((self.db.commits, self.db.rollbacks), (1, 0))
        self.assertTrue(self.db.cur.closed)

    def test_invalid_amounts_do_not_execute(self):
        for value in [0, -1, "invalid", "1.2345", "1.0000", "1000000000000000", "NaN", "Infinity"]:
            with self.subTest(value=value):
                payload = deepcopy(self.payload)
                payload["details"][0]["cltAmt"] = value
                self.assertEqual(self.client.put(self.url, json=payload).status_code, 422)
        self.assertEqual(self.db.cur.calls, [])

    def test_empty_duplicate_and_missing_inputs(self):
        cases = [{**self.payload, "details": []}, {**self.payload, "areaCd": " "},
                 {**self.payload, "cltBilDt": "2026-02-30"}, {**self.payload, "cltBilNo": "x" * 21}]
        duplicate = deepcopy(self.payload)
        duplicate["details"][1]["slRlseNo"] = " " + duplicate["details"][0]["slRlseNo"] + " "
        cases.append(duplicate)
        for field in ["areaCd", "cltBilNo", "cltBilDt", "details"]:
            payload = deepcopy(self.payload)
            del payload[field]
            cases.append(payload)
        for payload in cases:
            with self.subTest(payload=payload):
                self.assertEqual(self.client.put(self.url, json=payload).status_code, 422)
        self.assertEqual(self.db.cur.calls, [])

    def test_identity_and_generated_number_cannot_be_supplied(self):
        for field in ["chnlCd", "usrId", "cltCoCd"]:
            self.assertEqual(self.client.put(self.url, json={**self.payload, field: "spoofed"}).status_code, 422)
        self.assertEqual(self.db.cur.calls, [])

    def test_authentication_and_missing_identity(self):
        for user in [{}, {"chnlCd": "C"}, {"usrId": "U"}]:
            self.user = user
            self.assertEqual(self.client.put(self.url, json=self.payload).status_code, 401)
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.put(self.url, json=self.payload).status_code, (401, 403))
        self.assertEqual(self.db.cur.calls, [])

    def test_business_errors_roll_back_without_retry(self):
        for message in ["수금번호가 없습니다.", "거래처가 일치하지 않습니다.", "영업지역이 일치하지 않습니다.",
                        "미수잔액을 초과했습니다."]:
            with self.subTest(message=message):
                self.db = FakeDb()
                self.db.cur.error = pyodbc.Error("42000", f"[SQL Server]{message} (50001)")
                response = self.client.put(self.url, json=self.payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {"detail": message})
                self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))
                self.assertEqual(len(self.db.cur.calls), 1)
                self.assertTrue(self.db.cur.closed)

    def test_system_error_uses_safe_handler(self):
        self.db.cur.error = pyodbc.Error("08001", "server=private; driver=internal")
        response = self.client.put(self.url, json=self.payload)
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private", response.text)
        self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))

    def test_missing_failed_or_malformed_result_rolls_back(self):
        for row in [None, ("ERR", None, None, None, None, None, None, None, None, None),
                    ("OK", None, "C", "100", "CO", Decimal("1"), 1, 0, 1, 0)]:
            with self.subTest(row=row):
                self.db = FakeDb()
                self.db.cur.row = row
                self.assertEqual(self.client.put(self.url, json=self.payload).status_code, 500)
                self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))

    def test_row_count_messages_are_skipped(self):
        self.db.cur.description = None
        self.assertEqual(self.client.put(self.url, json=self.payload).status_code, 200)
        self.assertEqual(self.db.commits, 1)

    def test_deferred_sql_and_commit_errors_roll_back(self):
        for field in ["deferred_error", "commit_error"]:
            self.db = FakeDb()
            target = self.db.cur if field == "deferred_error" else self.db
            setattr(target, field, pyodbc.Error("08001", "private"))
            self.assertEqual(self.client.put(self.url, json=self.payload).status_code, 500)
            self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))
            self.assertEqual(len(self.db.cur.calls), 1)

    def test_openapi(self):
        schema = app.openapi()
        operation = schema["paths"][self.url]["put"]
        self.assertEqual(operation["tags"], ["SAL - 수금관리"])
        self.assertEqual(operation["summary"], "Update Collection")
        self.assertTrue(operation["security"])
        self.assertEqual(len(schema["components"]["schemas"]["CltBilUpdReq"]["properties"]), 12)
        self.assertEqual(len(schema["components"]["schemas"]["CltBilUpdRes"]["properties"]), 15)
        self.assertIn("/sal/clt/bil/mst/list", schema["paths"])
        self.assertIn("post", schema["paths"]["/sal/clt/bil/insert"])
        self.assertIn("/sal/sl/mst/insert", schema["paths"])
        self.assertEqual(sum(route.path == self.url and "PUT" in getattr(route, "methods", set()) for route in app.routes), 1)

    def test_final_details_add_change_and_exclusion_are_passed_to_db(self):
        import json
        original = deepcopy(self.payload["details"])
        self.payload["cltBilDt"] = "2026-10-20"
        self.payload["details"] = [
            {**original[0], "cltAmt": "8000000.125", "cltRmk": "금액 및 비고 수정"},
            {"slRlseNo": "NEW-ORDER", "cltAmt": "0.001", "cltRmk": "추가"},
        ]
        self.db.cur.row = ("OK", self.payload["cltBilNo"], "C250915-SY", "100", "PRS-C001",
                           Decimal("8000000.126"), 2, 1, 1, 1)
        response = self.client.put(self.url, json=self.payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["cltAmt"], "8000000.126")
        self.assertEqual([response.json()[key] for key in ["insCnt", "updCnt", "delCnt"]], [1, 1, 1])
        sql, params = self.db.cur.calls[0]
        self.assertEqual(params[3].isoformat(), "2026-10-20")
        self.assertEqual(json.loads(params[4]), self.payload["details"])
        self.assertNotIn(original[1]["slRlseNo"], params[4])
        self.assertEqual(response.json()["cltBilNo"], self.payload["cltBilNo"])
        self.assertNotIn("FF_NO_FMT", sql)
        self.assertNotIn("TB_SYS_NO_FMT", sql)
        self.assertNotIn("TB_SL_CLT_BIL", sql)
        self.assertEqual(len(self.db.cur.calls), 1)


if __name__ == "__main__":
    unittest.main()
