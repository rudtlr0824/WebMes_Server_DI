from copy import deepcopy
from datetime import date, datetime
from decimal import Decimal
from types import SimpleNamespace
import unittest

from fastapi.testclient import TestClient
import pyodbc

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from app.schemas.sal.clt_bil_upd_schema import CltBilUpdReq


class FakeDb:
    def __init__(self):
        self.rows = []
        self.calls = []
        self.error = None

    def execute(self, sql, params):
        self.calls.append((str(sql), params))
        if self.error:
            raise self.error
        return SimpleNamespace(mappings=lambda: SimpleNamespace(all=lambda: self.rows))


class CltBilDtlApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {"chnlCd": "C250915-SY"}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = "/sal/clt/bil/detail/AP261019-0001"
        self.params = {"areaCd": "100"}
        self.master = {
            "CLT_BIL_NO": "AP261019-0001", "CLT_BIL_DT": date(2026, 10, 19), "AREA_CD": "100",
            "CO_NO": "PRS-C001", "CO_NM": "세림오토모텍", "CLT_CD": None,
            "BANK_ACCT_CD": None, "BANK_ACCT_NM": None, "CLT_USR_NM": "SY",
            "MST_CLT_AMT": Decimal("999999999999999.999"), "BIL_RMK": "마스터 비고",
            "CRE_USR_ID": "SY", "CRE_DT": datetime(2026, 10, 19, 17, 30),
            "UPD_USR_ID": None, "UPD_DT": None,
        }
        self.detail = {
            "RN": 1, "CLT_BIL_SEQ": Decimal("1"), "SL_RLSE_NO": "S261007-0002",
            "SL_RLSE_DT": date(2026, 10, 7), "SUPPLY_AMT": Decimal("123.001"),
            "TAX_AMT": Decimal("17.002"), "SL_AMT": Decimal("999.123"),
            "CLT_AMT": Decimal("100.001"), "CLT_RMK": "디테일 비고",
            "TOTAL_CLT_AMT": Decimal("300.002"), "OTHER_CLT_AMT": Decimal("200.001"),
            "RMN_AMT": Decimal("699.121"), "MAX_EDIT_AMT": Decimal("799.122"),
        }
        self.db.rows = [{**self.master, **self.detail}]

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_all_28_columns_mapping_precision_and_order(self):
        self.db.rows.append({**self.master, **self.detail, "RN": 2, "CLT_BIL_SEQ": Decimal("2"), "SL_RLSE_NO": "S261007-0012"})
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body, {
            "cltBilCd": None, "cltDcRt": None, "mstCltDcAmt": "0", "lossFlg": None, "mstSettleAmt": None,
            "cltBilNo": "AP261019-0001", "cltBilDt": "2026-10-19", "areaCd": "100",
            "coNo": "PRS-C001", "coNm": "세림오토모텍", "cltCd": None, "bankAcctCd": None,
            "bankAcctNm": None, "cltUsrNm": "SY", "mstCltAmt": "999999999999999.999",
            "bilRmk": "마스터 비고", "creUsrId": "SY", "creDt": "2026-10-19T17:30:00",
            "updUsrId": None, "updDt": None,
            "details": [{
                "cltDcAmt": "0", "settleAmt": None, "totalDcAmt": "0", "otherDcAmt": "0", "totalSettleAmt": None,
                "rn": index, "cltBilSeq": str(index), "slRlseNo": number, "slRlseDt": "2026-10-07",
                "supplyAmt": "123.001", "taxAmt": "17.002", "slAmt": "999.123", "cltAmt": "100.001",
                "cltRmk": "디테일 비고", "totalCltAmt": "300.002", "otherCltAmt": "200.001",
                "rmnAmt": "699.121", "maxEditAmt": "799.122",
            } for index, number in [(1, "S261007-0002"), (2, "S261007-0012")]],
        })
        sql, params = self.db.calls[0]
        self.assertIn("EXEC dbo.SP_SAL_CLT_BIL_DTL_LIST", sql)
        self.assertEqual(params, {"chnl_cd": "C250915-SY", "area_cd": "100", "clt_bil_no": "AP261019-0001"})
        self.assertEqual(len(self.db.calls), 1)

    def test_master_without_details_and_partial_null_keys(self):
        for missing in [{"CLT_BIL_SEQ": None}, {"SL_RLSE_NO": None}, {"CLT_BIL_SEQ": None, "SL_RLSE_NO": None}]:
            with self.subTest(missing=missing):
                self.db.rows = [{**self.master, **self.detail, **missing}]
                response = self.client.get(self.url, params=self.params)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["details"], [])
                self.assertEqual(response.json()["bilRmk"], "마스터 비고")

    def test_nullable_values_and_string_dates(self):
        self.db.rows = [{"CLT_BIL_NO": "AP261019-0001", "CLT_BIL_DT": "2026-10-19",
                         "CRE_DT": "2026-10-19 17:30:00", "CLT_BIL_SEQ": 1, "SL_RLSE_NO": "SO-1"}]
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIsNone(body["mstCltAmt"])
        self.assertIsNone(body["details"][0]["cltAmt"])
        self.assertEqual(body["creDt"], "2026-10-19T17:30:00")

    def test_empty_query_result_is_404(self):
        self.db.rows = []
        self.assertEqual(self.client.get(self.url, params=self.params).status_code, 404)

    def test_business_not_found_or_wrong_area_uses_existing_handler(self):
        self.db.error = pyodbc.Error("42000", "[SQL Server]Collection master not found. (50001)")
        response = self.client.get(self.url, params={"areaCd": "wrong-area"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "Collection master not found."})
        self.assertEqual(self.db.calls[0][1]["area_cd"], "wrong-area")

    def test_invalid_parameters_do_not_query(self):
        cases = [(self.url, {}, 422), (self.url, {"areaCd": ""}, 422),
                 (self.url, {"areaCd": " "}, 400), (self.url, {"areaCd": "x" * 21}, 422),
                 ("/sal/clt/bil/detail/" + "x" * 21, self.params, 422),
                 ("/sal/clt/bil/detail/%20", self.params, 400)]
        for url, params, status in cases:
            with self.subTest(url=url, params=params):
                self.assertEqual(self.client.get(url, params=params).status_code, status)
        self.assertEqual(self.db.calls, [])

    def test_bound_parameters_trim_and_authenticated_channel(self):
        self.user = {"chnlCd": "another-channel"}
        response = self.client.get("/sal/clt/bil/detail/%20x';--%20", params={"areaCd": " 100 ", "chnlCd": "spoofed"})
        self.assertEqual(response.status_code, 200)
        sql, params = self.db.calls[0]
        self.assertEqual(params, {"chnl_cd": "another-channel", "area_cd": "100", "clt_bil_no": "x';--"})
        self.assertNotIn("x';--", sql)

    def test_authentication_and_missing_channel(self):
        self.user = {}
        self.assertEqual(self.client.get(self.url, params=self.params).status_code, 401)
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get(self.url, params=self.params).status_code, (401, 403))
        self.assertEqual(self.db.calls, [])

    def test_database_system_error_does_not_leak(self):
        self.db.error = pyodbc.Error("08001", "server=private; driver=internal")
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private", response.text)

    def test_response_fields_can_be_selected_for_update(self):
        body = self.client.get(self.url, params=self.params).json()
        payload = {key: body[key] for key in ["areaCd", "cltBilNo", "cltBilDt", "cltCd", "bankAcctCd", "bankAcctNm", "cltUsrNm", "bilRmk"]}
        payload["details"] = [{key: detail[key] for key in ["slRlseNo", "cltAmt", "cltRmk"]} for detail in body["details"]]
        parsed = CltBilUpdReq.model_validate(payload)
        self.assertEqual(parsed.details[0].cltAmt, Decimal("100.001"))

    def test_openapi_and_existing_routes(self):
        schema = app.openapi()
        path = "/sal/clt/bil/detail/{cltBilNo}"
        operation = schema["paths"][path]["get"]
        self.assertEqual(operation["tags"], ["SAL - 수금관리"])
        self.assertEqual(operation["summary"], "Get Collection Detail")
        self.assertTrue(operation["security"])
        self.assertEqual([(param["name"], param["in"], param["required"]) for param in operation["parameters"]], [("cltBilNo", "path", True), ("areaCd", "query", True)])
        self.assertEqual(len(schema["components"]["schemas"]["CltBilDtlResponse"]["properties"]), 21)
        self.assertEqual(len(schema["components"]["schemas"]["CltBilDtlItem"]["properties"]), 18)
        for existing, method in [("/sal/clt/bil/mst/list", "get"), ("/sal/clt/bil/list", "get"), ("/sal/clt/bil/insert", "post"), ("/sal/clt/bil/update", "put")]:
            self.assertIn(method, schema["paths"][existing])
        self.assertEqual(sum(route.path == path and "GET" in getattr(route, "methods", set()) for route in app.routes), 1)


if __name__ == "__main__":
    unittest.main()
