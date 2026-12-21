from decimal import Decimal
from types import SimpleNamespace
import unittest

import pyodbc
from fastapi.testclient import TestClient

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


class CltStatusApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {"chnlCd": "channel-one"}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.params = {"ym": "2026-10"}
        self.summary_params = {"ym": "2026-10"}
        self.urls = ["/sal/clt/status/list", "/sal/clt/status/summary", "/sal/clt/status/history/S261007-0002"]

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_all_statuses_filters_and_procedure_binding(self):
        for state in "ANPCOZ":
            bindings = []
            for url, proc in zip(self.urls[:2], ["LIST", "SUM"]):
                self.db.rows = [] if proc == "LIST" else [{"TOTAL_SALE_AMT": Decimal(0), "TOTAL_CLT_AMT": Decimal(0), "TOTAL_RMN_AMT": Decimal(0), "CO_CNT": 0}]
                response = self.client.get(url, params={**(self.summary_params if proc == "SUM" else self.params), "cltSt": state, "coNo": " CO-1 ", "areaCd": "100", "slUsrId": "SY"})
                self.assertEqual(response.status_code, 200, response.text)
                sql, bound = self.db.calls[-1]
                self.assertIn("EXEC dbo.SP_SAL_CLT_STATUS_" + proc, sql)
                self.assertNotIn("CO-1", sql)
                self.assertEqual(bound, {"chnl_cd": "channel-one", "ym": "2026-10", "co_no": "CO-1", "area_cd": "100", **({"clt_st": state, "sl_usr_id": "SY"} if proc == "LIST" else {})})
                bindings.append(bound)
            self.assertNotIn("clt_st", bindings[1])

    def test_list_all_columns_decimal_null_and_status_passthrough(self):
        from app.schemas.sal.clt_status_list_schema import CltStatusListItem
        for state in "NPCOZ":
            self.db.rows = [{"RN": 1, "SL_RLSE_NO": "SO-1", "CLT_ST": state, "CLT_ST_NM": "DB 상태명", "SL_AMT": Decimal("123456789012345.1234"), "RMN_AMT": Decimal("-7.0001")}]
            response = self.client.get(self.urls[0], params=self.params)
            self.assertEqual(response.status_code, 200)
            item = response.json()["items"][0]
            self.assertEqual(set(item), set(CltStatusListItem.model_fields))
            self.assertEqual(len(item), 27)
            self.assertEqual(item["cltSt"], state)
            self.assertEqual(item["cltStNm"], "DB 상태명")
            self.assertEqual(item["slAmt"], "123456789012345.1234")
            self.assertEqual(item["rmnAmt"], "-7.0001")
            self.assertIsNone(item["lastCltDt"])

    def test_empty_list_and_history_are_success(self):
        for url in (self.urls[0], self.urls[2]):
            response = self.client.get(url, params=self.summary_params if url.endswith("summary") else self.params)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {"items": []})

    def test_summary_zero_and_precise_values_are_db_values(self):
        for value in [Decimal("0"), Decimal("123456789012345.1234")]:
            self.db.rows = [{"TOTAL_SALE_AMT": value, "TOTAL_CLT_AMT": value, "TOTAL_RMN_AMT": Decimal("-9.01"), "CO_CNT": 7}]
            response = self.client.get(self.urls[1], params=self.summary_params)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {"totalPrevRmnAmt": None, "totalSaleAmt": str(value), "totalCltAmt": str(value), "totalDcAmt": None, "totalRmnAmt": "-9.01", "coCnt": 7})

    def test_summary_missing_required_row_is_not_fabricated(self):
        self.assertEqual(self.client.get(self.urls[1], params=self.summary_params).status_code, 500)

    def test_history_all_columns_order_dates_and_amounts(self):
        from app.schemas.sal.clt_status_hist_schema import CltStatusHistItem
        self.db.rows = [{"RN": i, "SL_RLSE_NO": "S261007-0002", "SL_RLSE_DT": "2026-10-07", "CLT_BIL_NO": f"AP-{i}", "CLT_BIL_DT": dt, "MST_CLT_AMT": Decimal("3000000"), "CLT_AMT": Decimal("1000000.1234"), "CLT_BIL_SEQ": Decimal(i), "CLT_RMK": "디테일 비고", "BIL_RMK": "마스터 비고", "CRE_USR_ID": "SY", "CRE_DT": "2026-10-19 17:30:00", "UPD_USR_ID": "SY", "UPD_DT": "2026-10-19 18:30:00"} for i, dt in [(1, "2026-10-19"), (2, "2026-10-18")]]
        response = self.client.get(self.urls[2])
        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual([i["cltBilNo"] for i in items], ["AP-1", "AP-2"])
        for row, item in zip(self.db.rows, items):
            self.assertEqual(len(item), 28)
            self.assertEqual(set(item), set(CltStatusHistItem.model_fields))
            self.assertEqual(item["mstCltAmt"], "3000000")
            self.assertEqual(item["cltAmt"], "1000000.1234")
            for field, sql in [("cltBilDt", "CLT_BIL_DT"), ("creDt", "CRE_DT"), ("updDt", "UPD_DT"), ("cltRmk", "CLT_RMK"), ("bilRmk", "BIL_RMK")]:
                self.assertEqual(item[field], row[sql])
        sql, params = self.db.calls[0]
        self.assertIn("EXEC dbo.SP_SAL_CLT_STATUS_HIST", sql)
        self.assertEqual(params, {"chnl_cd": "channel-one", "sl_rlse_no": "S261007-0002", "ym": None})

    def test_invalid_filters_never_query(self):
        for url, cases in [
            (self.urls[0], [({}, 422), ({"fmDt": "2026-01-01", "toDt": "2026-12-31"}, 422), *[({"ym": ym}, 422) for ym in ["202610", "2026-10-21", "2026-00", "2026-13", "0000-10", "", "2026-1", " 2026-10"]], *[({**self.params, key: value}, 422) for key, value in [("cltSt", "X"), ("coNo", "x"*21), ("areaCd", "x"*21), ("slUsrId", "x"*51)]]]),
            (self.urls[1], [({}, 422), ({"fmDt": "2026-01-01", "toDt": "2026-12-31"}, 422), ({"ym": "2026-13"}, 422)]),
        ]:
            for params, code in cases:
                with self.subTest(url=url, params=params):
                    self.assertEqual(self.client.get(url, params=params).status_code, code)
        self.assertEqual(self.client.get("/sal/clt/status/history/"+"x"*51).status_code, 422)
        self.assertEqual(self.client.get("/sal/clt/status/history/%20").status_code, 400)
        self.assertEqual(self.db.calls, [])

    def test_defaults_normalization_same_day_and_bound_injection(self):
        for url in self.urls[:2]:
            self.db.rows = [{"TOTAL_SALE_AMT": 0, "TOTAL_CLT_AMT": 0, "TOTAL_RMN_AMT": 0, "CO_CNT": 0}] if url.endswith("summary") else []
            response = self.client.get(url, params={**(self.summary_params if url.endswith("summary") else self.params), "coNo": "null", "areaCd": " ", "slUsrId": "x';--"})
            self.assertEqual(response.status_code, 200)
            sql, bound = self.db.calls[-1]
            self.assertEqual(bound.get("clt_st"), None if url.endswith("summary") else "A")
            self.assertIsNone(bound["co_no"])
            self.assertIsNone(bound["area_cd"])
            self.assertEqual(bound.get("sl_usr_id"), None if url.endswith("summary") else "x';--")
            self.assertNotIn("x';--", sql)

    def test_channel_comes_only_from_login(self):
        self.user = {"chnlCd": "channel-two"}
        for url in self.urls:
            self.db.rows = [{"TOTAL_SALE_AMT": 0, "TOTAL_CLT_AMT": 0, "TOTAL_RMN_AMT": 0, "CO_CNT": 0}] if url.endswith("summary") else []
            self.assertEqual(self.client.get(url, params={**(self.summary_params if url.endswith("summary") else self.params), "chnlCd": "attacker"}).status_code, 200)
            self.assertEqual(self.db.calls[-1][1]["chnl_cd"], "channel-two")

    def test_missing_channel_and_authentication(self):
        self.user = {}
        for url in self.urls:
            self.assertEqual(self.client.get(url, params=self.summary_params if url.endswith("summary") else self.params).status_code, 401)
        del app.dependency_overrides[get_current_user]
        for url in self.urls:
            self.assertIn(self.client.get(url, params=self.summary_params if url.endswith("summary") else self.params).status_code, (401, 403))
        self.assertEqual(self.db.calls, [])

    def test_db_errors_use_existing_safe_handler(self):
        self.db.error = pyodbc.Error("08001", "server=private; driver=internal")
        for url in self.urls:
            response = self.client.get(url, params=self.summary_params if url.endswith("summary") else self.params)
            self.assertEqual(response.status_code, 500)
            self.assertEqual(set(response.json()), {"detail"})
            self.assertNotIn("private", response.text)

    def test_swagger_and_existing_routes(self):
        schema = app.openapi()
        for url, summary in zip([*self.urls[:2], "/sal/clt/status/history/{slRlseNo}"], ["List", "Summary", "History"]):
            operation = schema["paths"][url]["get"]
            self.assertEqual(operation["tags"], ["SAL - 수금현황"])
            self.assertEqual(operation["summary"], "Get Collection Status " + summary)
            self.assertTrue(operation["security"])
            self.assertNotIn("chnlCd", [p["name"] for p in operation["parameters"]])
            self.assertEqual(sum(r.path == url and "GET" in getattr(r, "methods", set()) for r in app.routes), 1)
        for path in ["/sal/clt/bil/mst/list", "/sal/clt/bil/list", "/sal/clt/bil/detail/{cltBilNo}", "/sal/clt/bil/insert", "/sal/clt/bil/update", "/sal/clt/bil/delete", "/sal/sl/result/list"]:
            self.assertIn(path, schema["paths"])
        for model in ["CltStatusListItem", "CltStatusSumResponse", "CltStatusHistItem"]:
            for field in schema["components"]["schemas"][model]["properties"].values():
                self.assertTrue(field["description"])
                self.assertNotIn("?", field["description"])


if __name__ == "__main__":
    unittest.main()
