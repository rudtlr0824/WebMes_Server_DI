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


class CltBilListApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {"chnlCd": "C250915-SY"}
        self.previous_overrides = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = "/sal/clt/bil/list"
        self.params = {"fmDt": "2021-01-01", "toDt": "2030-01-01"}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous_overrides)

    def test_all_fields_decimal_dates_null_and_no_recalculation(self):
        from datetime import date, datetime
        self.db.rows = [{
            "RN": 1, "CLT_BIL_NO": "AP261019-0001", "CLT_BIL_DT": date(2026, 10, 19),
            "AREA_CD": "100", "CO_NO": "PRS-C001", "CO_NM": "세림오토모텍", "CLT_CD": None,
            "BANK_ACCT_CD": None, "BANK_ACCT_NM": None, "CLT_USR_NM": "SY",
            "CLT_AMT": Decimal("999999999999999.999"), "DTL_CNT": 2,
            "DTL_CLT_AMT": Decimal("123.001"), "BIL_RMK": "비고", "CRE_USR_ID": "SY",
            "CRE_DT": datetime(2026, 10, 19, 17, 30), "UPD_USR_ID": None, "UPD_DT": None,
        }]
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"items": [{
            "cltBilCd": None, "cltDcRt": None, "cltDcAmt": "0", "lossFlg": None, "settleAmt": None, "dtlDcAmt": "0",
            "rn": 1, "cltBilNo": "AP261019-0001", "cltBilDt": "2026-10-19",
            "areaCd": "100", "coNo": "PRS-C001", "coNm": "세림오토모텍", "cltCd": None,
            "bankAcctCd": None, "bankAcctNm": None, "cltUsrNm": "SY",
            "cltAmt": "999999999999999.999", "dtlCnt": 2, "dtlCltAmt": "123.001",
            "bilRmk": "비고", "creUsrId": "SY", "creDt": "2026-10-19T17:30:00",
            "updUsrId": None, "updDt": None,
        }]})
        self.assertEqual(self.db.calls[0][1], {"chnl_cd": "C250915-SY", "fm_dt": "2021-01-01",
                                              "to_dt": "2030-01-01", "co_no": None,
                                              "clt_bil_no": None, "area_cd": None})

    def test_optional_filters_separately_and_together(self):
        filters = [("coNo", "co_no", " PRS-C001 "), ("cltBilNo", "clt_bil_no", " AP261019 "),
                   ("areaCd", "area_cd", " 100 ")]
        for query, bound, value in filters:
            response = self.client.get(self.url, params={**self.params, query: value})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(self.db.calls[-1][1][bound], value.strip())
        response = self.client.get(self.url, params={**self.params, **{key: value for key, _, value in filters}})
        self.assertEqual(response.status_code, 200)
        sql, params = self.db.calls[-1]
        self.assertIn("EXEC dbo.SP_SAL_CLT_BIL_LIST", sql)
        for _, bound, value in filters:
            self.assertEqual(params[bound], value.strip())
            self.assertNotIn(value.strip(), sql)
        self.assertNotIn("LIKE", sql)

    def test_all_optional_empty_values_and_bound_search_text(self):
        for query, bound in [("coNo", "co_no"), ("cltBilNo", "clt_bil_no"), ("areaCd", "area_cd")]:
            for value in ["", "   ", "null", "None", "undefined", "x';--", "%_"]:
                with self.subTest(query=query, value=value):
                    response = self.client.get(self.url, params={**self.params, query: value})
                    self.assertEqual(response.status_code, 200)
                    sql, params = self.db.calls[-1]
                    expected = None if value.strip().lower() in ("", "null", "none", "undefined") else value
                    self.assertEqual(params[bound], expected)
                    if expected:
                        self.assertNotIn(expected, sql)

    def test_nullable_fields_and_string_dates(self):
        self.db.rows = [{"RN": 1}, {"RN": 2, "CLT_BIL_NO": "AP-2", "CLT_BIL_DT": "2026-10-19",
                                   "CRE_DT": "2026-10-19 17:30:00", "UPD_DT": "2026-10-20 18:00:00"}]
        response = self.client.get(self.url, params=self.params)
        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual(len(items), 2)
        self.assertEqual(len(items[0]), 24)
        self.assertTrue(all(value is None for key, value in items[0].items() if key not in ("rn", "cltDcAmt", "dtlDcAmt")))
        self.assertEqual(items[1]["creDt"], "2026-10-19T17:30:00")
        self.assertEqual(items[1]["updDt"], "2026-10-20T18:00:00")

    def test_optional_filter_length_limits(self):
        for key in ["coNo", "cltBilNo", "areaCd"]:
            self.assertEqual(self.client.get(self.url, params={**self.params, key: "x" * 21}).status_code, 422)
        self.assertEqual(self.db.calls, [])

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
            ({**self.params, "coNo": "x" * 21}, 422),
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
        self.assertEqual(operation["summary"], "Get Collection List")
        self.assertEqual([param["name"] for param in operation["parameters"]], ["fmDt", "toDt", "coNo", "cltBilNo", "areaCd"])
        self.assertTrue(operation["security"])
        self.assertEqual(len(schema["components"]["schemas"]["CltBilListItem"]["properties"]), 24)
        self.assertEqual(sum(route.path == self.url and "GET" in getattr(route, "methods", set()) for route in app.routes), 1)
        self.assertIn("/sal/sl/result/list", schema["paths"])
        self.assertIn("get", schema["paths"]["/sal/clt/bil/mst/list"])
        self.assertIn("post", schema["paths"]["/sal/clt/bil/insert"])
        self.assertIn("put", schema["paths"]["/sal/clt/bil/update"])


if __name__ == "__main__":
    unittest.main()
