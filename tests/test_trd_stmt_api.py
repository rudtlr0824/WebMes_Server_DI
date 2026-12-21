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
        self.rows = []
        self.calls = []
        self.error = None

    def execute(self, sql, params):
        self.calls.append((str(sql), params))
        if self.error:
            raise self.error
        return SimpleNamespace(mappings=lambda: SimpleNamespace(all=lambda: self.rows))


class TrdStmtApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {"chnlCd": "C250915-SY"}
        self.previous_overrides = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = "/sal/trd/stmt/list"
        self.params = {"fmDt": "2021-01-01", "toDt": "2030-01-01"}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous_overrides)

    def test_all_fields_decimal_and_null_pass_through(self):
        self.db.rows = [{
            "RN": 1, "INSRL_NO": "OUT-1", "INSRL_SEQ": Decimal("2"),
            "SL_RLSE_NO": "ORDER-1", "SL_RLSE_DT": "2026-01-01", "INAUD_DT": "2026-01-02",
            "CO_NO": "CO-1", "CO_NM": "Customer", "ITM_CD": "ITEM-1", "ITM_NM": "Item",
            "SL_ITM_QTY": Decimal("10.125"), "INAUD_QTY": Decimal("1.125"),
            "ITM_PRC": Decimal("0.000"), "SUPPLY_AMT": Decimal("123.456"),
            "TAX_AMT": Decimal("7.890"), "TOTAL_AMT": Decimal("555.555"), "INAUD_RMK": None,
        }]
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"items": [{
            "rn": 1, "insrlNo": "OUT-1", "insrlSeq": "2",
            "slRlseNo": "ORDER-1", "slRlseDt": "2026-01-01", "inaudDt": "2026-01-02",
            "coNo": "CO-1", "coNm": "Customer", "itmCd": "ITEM-1", "itmNm": "Item",
            "slItmQty": "10.125", "inaudQty": "1.125", "itmPrc": "0.000",
            "supplyAmt": "123.456", "taxAmt": "7.890", "totalAmt": "555.555", "inaudRmk": None,
        }]})
        sql, params = self.db.calls[0]
        self.assertIn("EXEC dbo.SP_SAL_TRD_STMT_LIST", sql)
        self.assertEqual(params, {"chnl_cd": "C250915-SY", "fm_dt": "2021-01-01", "to_dt": "2030-01-01", "co_no": None})

    def test_customer_binding_normalization_and_empty_results(self):
        for value, expected in [(None, None), ("", None), ("   ", None), ("null", None), (" CO-1 ", "CO-1"), ("x';--", "x';--")]:
            with self.subTest(value=value):
                params = dict(self.params)
                if value is not None:
                    params["coNo"] = value
                response = self.client.get(self.url, params=params)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), {"items": []})
                sql, bound = self.db.calls[-1]
                self.assertEqual(bound["co_no"], expected)
                self.assertNotIn("CO-1", sql)

    def test_nullable_numbers_and_order_fields(self):
        self.db.rows = [{"RN": 1, "INSRL_NO": "OUT-2", "INSRL_SEQ": Decimal("1")}]
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        row = response.json()["items"][0]
        for field in ["slRlseNo", "slRlseDt", "slItmQty", "inaudQty", "itmPrc", "supplyAmt", "taxAmt", "totalAmt", "inaudRmk"]:
            self.assertIsNone(row[field])

    def test_invalid_dates_and_customer_length_do_not_query(self):
        cases = [
            ({"fmDt": "invalid", "toDt": "2030-01-01"}, 422),
            ({"fmDt": "2026-01-01", "toDt": "2026-02-30"}, 422),
            ({"fmDt": "2026-02-01", "toDt": "2026-01-01"}, 400),
            ({"fmDt": "2026-01-01", "toDt": "9999-12-31"}, 400),
            ({"toDt": "2030-01-01"}, 422),
            ({**self.params, "coNo": "x" * 51}, 422),
        ]
        for params, status in cases:
            with self.subTest(params=params):
                self.assertEqual(self.client.get(self.url, params=params).status_code, status)
        self.assertEqual(self.db.calls, [])

    def test_same_day_and_authenticated_channel_only(self):
        self.user = {"chnlCd": "another-channel"}
        response = self.client.get(self.url, params={"fmDt": "2026-01-01", "toDt": "2026-01-01", "chnlCd": "C250915-SY"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.db.calls[0][1]["chnl_cd"], "another-channel")

    def test_missing_login_channel_does_not_query(self):
        self.user = {}
        self.assertEqual(self.client.get(self.url, params=self.params).status_code, 401)
        self.assertEqual(self.db.calls, [])

    def test_authentication_is_required(self):
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get(self.url, params=self.params).status_code, (401, 403))
        self.assertEqual(self.db.calls, [])

    def test_database_error_uses_existing_safe_handler(self):
        self.db.error = pyodbc.Error("08001", "server=private; driver=internal")
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(set(response.json()), {"detail"})
        self.assertNotIn("private", response.text)

    def test_openapi_registration(self):
        schema = app.openapi()
        operation = schema["paths"][self.url]["get"]
        self.assertEqual(operation["tags"], ["SAL - 거래명세서 발행"])
        self.assertEqual(operation["summary"], "Get Trade Statement List")
        self.assertEqual([param["name"] for param in operation["parameters"]], ["fmDt", "toDt", "coNo"])
        self.assertTrue(operation["security"])
        self.assertEqual(len(schema["components"]["schemas"]["TrdStmtItem"]["properties"]), 17)
        self.assertEqual(sum(route.path == self.url and "GET" in getattr(route, "methods", set()) for route in app.routes), 1)
        self.assertIn("/sal/sl/result/list", schema["paths"])


if __name__ == "__main__":
    unittest.main()
