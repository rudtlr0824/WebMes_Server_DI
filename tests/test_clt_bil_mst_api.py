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


class CltBilMstApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {"chnlCd": "C250915-SY"}
        self.previous_overrides = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = "/sal/clt/bil/mst/list"
        self.params = {"fmDt": "2021-01-01", "toDt": "2030-01-01"}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous_overrides)

    def test_amounts_statuses_and_all_fields_pass_through(self):
        statuses = ["미수", "부분수금", "수금완료", "초과수금", "금액없음"]
        for index, state in enumerate(statuses):
            self.db.rows.append({
                "RN": index + 1, "SL_RLSE_NO": f"SO-{index}", "SL_RLSE_DT": "2026-10-19",
                "CO_NO": "CO-1", "CO_NM": "테스트 거래처",
                "SUPPLY_AMT": Decimal("123456789012345.1234"), "TAX_AMT": None,
                "SL_AMT": Decimal("0.0000"), "CLT_AMT": Decimal("0.0000"),
                "RMN_AMT": Decimal("-7.1234"), "CLT_ST": state,
            })
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual(len(items), 5)
        mapping = {"RN": "rn", "SL_RLSE_NO": "slRlseNo", "SL_RLSE_DT": "slRlseDt",
                   "CO_NO": "coNo", "CO_NM": "coNm", "SUPPLY_AMT": "supplyAmt",
                   "TAX_AMT": "taxAmt", "SL_AMT": "slAmt", "CLT_AMT": "cltAmt",
                   "RMN_AMT": "rmnAmt", "CLT_ST": "cltSt"}
        for source, item in zip(self.db.rows, items):
            self.assertEqual(item, {"cltDcAmt": "0", "settleAmt": None, **{mapping[key]: str(value) if isinstance(value, Decimal) else value
                                    for key, value in source.items()}})
        sql, params = self.db.calls[0]
        self.assertIn("EXEC dbo.SP_SAL_CLT_BIL_MST_LIST", sql)
        self.assertEqual(params, {"chnl_cd": "C250915-SY", "fm_dt": "2021-01-01",
                                  "to_dt": "2030-01-01", "co_no": None})

    def test_nullable_fields(self):
        self.db.rows = [{"RN": 1}]
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["items"][0]), 13)
        self.assertTrue(all(value is None for key, value in response.json()["items"][0].items() if key not in ("rn", "cltDcAmt")))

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

    def test_invalid_dates_and_customer_length_do_not_query(self):
        cases = [
            ({"fmDt": "invalid", "toDt": "2030-01-01"}, 422),
            ({"fmDt": "2026-01-01", "toDt": "2026-02-30"}, 422),
            ({"fmDt": "2026-02-01", "toDt": "2026-01-01"}, 400),
            ({"fmDt": "2026-01-01", "toDt": "9999-12-31"}, 400),
            ({"toDt": "2030-01-01"}, 422),
            ({"fmDt": "2026-01-01"}, 422),
            ({}, 422),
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
        self.assertEqual(operation["tags"], ["SAL - \uc218\uae08\uad00\ub9ac"])
        self.assertEqual(operation["summary"], "Get Collection Sales Order List")
        self.assertEqual([param["name"] for param in operation["parameters"]], ["fmDt", "toDt", "coNo"])
        self.assertTrue(operation["security"])
        self.assertEqual(len(schema["components"]["schemas"]["CltBilMstItem"]["properties"]), 13)
        self.assertEqual(sum(route.path == self.url and "GET" in getattr(route, "methods", set()) for route in app.routes), 1)
        self.assertIn("/sal/sl/result/list", schema["paths"])


if __name__ == "__main__":
    unittest.main()
