from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
import unittest
from xml.etree.ElementTree import fromstring

import pyodbc
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from app.schemas.inaud.comm_itm_out_schema import INSERT_EXAMPLE

BASE = "/comm/item/out"


class Cursor:
    def __init__(self):
        self.calls = []
        self.description = None
        self.rows = []
        self.read_rows = []
        self.error = None
        self.deferred_error = False
        self.invalid_result = None
        self.count_message = False
        self.closed = False

    def execute(self, sql, params=()):
        self.calls.append((sql, params))
        self.description = None
        if sql.startswith("IF @@TRANCOUNT"):
            return
        if self.error:
            raise self.error
        if "_LIST" in sql:
            self.rows = self.read_rows
        elif "OUT_INSERT" in sql:
            items = fromstring(params[4]).findall("ITEM")
            self.rows = [{"RTN_CD": "OK", "RTN_MSG": "출고 완료", "INSRL_NO": "O261028-0009",
                          "RQST_ITM_NO": params[1], "OUT_ITM_CNT": len(items),
                          "TOTAL_OUT_QTY": Decimal(sum(int(item.findtext("OUT_QTY")) for item in items))}]
        else:
            self.rows = [{"RTN_CD": "OK", "RTN_MSG": "삭제 완료", "INSRL_NO": params[1], "INSRL_SEQ": params[2],
                          "RQST_ITM_NO": "DO261028-0001", "RQST_ITM_SEQ": Decimal(1), "DEL_OUT_QTY": Decimal("6.00000"), "DEL_MAST_CNT": 0}]
        if self.invalid_result:
            self.rows = self.invalid_result(self.rows)
        self.columns = list(self.rows[0]) if self.rows else ["RN"]
        self.description = None if self.count_message else [(key,) for key in self.columns]

    def fetchall(self):
        return [tuple(row[key] for key in self.columns) for row in self.rows]

    def nextset(self):
        if self.description is None and self.count_message and self.calls[-1][0].startswith("EXEC"):
            self.description = [(key,) for key in self.columns]
            return True
        if self.deferred_error and self.description is not None:
            raise pyodbc.Error("42000", "[SQL Server]late system error (1234)")
        return False

    def close(self):
        self.closed = True


class Db:
    def __init__(self):
        self.cur = Cursor()
        self.commits = self.rollbacks = self.connections = 0
        self.commit_error = False

    def connection(self):
        self.connections += 1
        return SimpleNamespace(connection=SimpleNamespace(cursor=lambda: self.cur))

    def commit(self):
        if self.commit_error:
            raise RuntimeError("commit failed")
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class CommOutTests(unittest.TestCase):
    def setUp(self):
        self.db = Db()
        self.user = {"chnlCd": "C250915-SY", "usrId": "ACTUAL"}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_multiple_items_xml_policy_binding_and_commit(self):
        response = self.client.post(BASE, json=INSERT_EXAMPLE, params={"allowNegativeStock": 1, "chnlCd": "FORGED"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["totalOutQty"], "8")
        self.assertEqual(response.json()["insrlNo"], "O261028-0009")
        sql, params = self.db.cur.calls[-1]
        self.assertIn("EXEC dbo.SP_COMM_ITM_OUT_INSERT", sql)
        self.assertEqual(sql.count("?"), 7)
        self.assertEqual(params[:2], ("C250915-SY", INSERT_EXAMPLE["rqstItmNo"]))
        self.assertEqual(params[-2:], ("ACTUAL", 0))
        root = fromstring(params[4])
        self.assertEqual(root.tag, "ITEMS")
        self.assertEqual([(int(n.findtext("RQST_ITM_SEQ")), int(n.findtext("OUT_QTY"))) for n in root], [(1, 6), (2, 2)])
        self.assertEqual((self.db.connections, self.db.commits, self.db.rollbacks), (1, 1, 0))
        self.assertTrue(self.db.cur.calls[0][0].startswith("IF @@TRANCOUNT"))
        self.assertTrue(self.db.cur.closed)

    def test_single_item(self):
        response = self.client.post(BASE, json={**INSERT_EXAMPLE, "items": [{"rqstItmSeq": 1, "outQty": 1}]})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["outItmCnt"], 1)

    def test_invalid_quantities_and_sequences(self):
        for quantity in [0, -1, 1.5, 1.0, "1", True, 2147483648, None]:
            self.assertEqual(self.client.post(BASE, json={**INSERT_EXAMPLE, "items": [{"rqstItmSeq": 1, "outQty": quantity}]}).status_code, 422)
        for sequence in [0, 1000, 1.5, "1", True]:
            self.assertEqual(self.client.post(BASE, json={**INSERT_EXAMPLE, "items": [{"rqstItmSeq": sequence, "outQty": 1}]}).status_code, 422)
        self.assertEqual(self.db.connections, 0)

    def test_empty_duplicate_and_missing_inputs(self):
        for items in [[], [{"rqstItmSeq": 1, "outQty": 1}] * 2, [{"rqstItmSeq": 1}], [{"outQty": 1}]]:
            self.assertEqual(self.client.post(BASE, json={**INSERT_EXAMPLE, "items": items}).status_code, 422)
        for key in INSERT_EXAMPLE:
            self.assertEqual(self.client.post(BASE, json={k: v for k, v in INSERT_EXAMPLE.items() if k != key}).status_code, 422)
        for fields in [{"locCd": " "}, {"locCd": "x" * 21}, {"rqstItmNo": "x" * 51}, {"inaudDt": "1752-12-31"}, {"inaudDt": "2026-02-30"}]:
            self.assertEqual(self.client.post(BASE, json={**INSERT_EXAMPLE, **fields}).status_code, 422)
        self.assertEqual(self.db.connections, 0)

    def test_injection_and_policy_are_not_body_fields(self):
        for key in ["chnlCd", "loginUsrId", "allowNegativeStock", "ALLOW_NEGATIVE_STOCK", "itemsXml", "insrlNo"]:
            self.assertEqual(self.client.post(BASE, json={**INSERT_EXAMPLE, key: "forged"}).status_code, 422)
        self.assertEqual(self.client.post(BASE, json={**INSERT_EXAMPLE, "items": [{"rqstItmSeq": 1, "outQty": 1, "rqstItmCd": "forged"}]}).status_code, 422)
        self.assertEqual(self.db.connections, 0)

    def test_delete_uses_issue_key_and_user(self):
        response = self.client.delete(BASE + "/history", params={"insrlNo": "O261028-0009", "insrlSeq": 12})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["insrlSeq"], 12)
        self.assertEqual(response.json()["delOutQty"], "6.00000")
        self.assertEqual(response.json()["delMastCnt"], 0)
        sql, params = self.db.cur.calls[-1]
        self.assertIn("@INSRL_SEQ = ?", sql)
        self.assertEqual(params, ("C250915-SY", "O261028-0009", 12, "ACTUAL"))

    def test_bad_delete_keys(self):
        for query in [{}, {"rqstItmNo": "N", "rn": 1}, {"insrlNo": " " , "insrlSeq": 1}, {"insrlNo": "x" * 16, "insrlSeq": 1}, {"insrlNo": "N", "insrlSeq": 0}, {"insrlNo": "N", "insrlSeq": 100000}]:
            self.assertEqual(self.client.delete(BASE + "/history", params=query).status_code, 422)
        self.assertEqual(self.db.connections, 0)

    def test_lists_empty_and_parameter_names(self):
        self.assertEqual(self.client.get(BASE, params={"fmDt": "2026-10-01", "search": " N "}).json()["data"], [])
        self.assertEqual(self.db.cur.calls[-1][1], ("C250915-SY", "2026-10-01", None, "N"))
        response = self.client.get(BASE + "/detail", params={"rqstItmNo": "N"})
        self.assertEqual(response.json()["data"], [])
        self.assertIn("OUT_DTL_LIST", self.db.cur.calls[-1][0])
        self.assertEqual(self.db.cur.calls[-1][1], ("C250915-SY", "N"))
        response = self.client.get(BASE + "/history", params={"fmDt": "2026-10-01", "toDt": "2026-10-31"})
        self.assertEqual(response.json()["data"], [])
        self.assertIn("OUT_HIST_LIST", self.db.cur.calls[-1][0])
        self.assertEqual(self.db.cur.calls[-1][1], ("C250915-SY", None, "2026-10-01", "2026-10-31"))
        history_params = self.client.get("/openapi.json").json()["paths"][BASE + "/history"]["get"]["parameters"]
        self.assertEqual({param["name"] for param in history_params}, {"fmDt", "toDt"})
        self.assertTrue(all(not param.get("required", False) for param in history_params))
        self.assertEqual(self.db.commits, 0)

    def test_decimal_status_and_null_mapping(self):
        self.db.cur.read_rows = [{"RN": 1, "CHNL_CD": "C250915-SY", "RQST_ITM_NO": "N", "RQST_ITM_SEQ": Decimal(1),
            "RQST_ITM_CD": "I", "ITM_NM": None, "ITM_SZ_NM": None, "UOM_CD": None,
            "RQST_ITM_QTY": Decimal("15.0000000000001"), "OUT_QTY": Decimal("6.0000000000000"), "RMN_QTY": Decimal("9.0000000000001"),
            "RQST_ITM_RSN": None, "RQST_ITM_RMK": None, "OUT_STS": "P", "OUT_STS_NM": "부분출고", "OUT_POSS_FLG": "Y"}]
        response = self.client.get(BASE + "/detail", params={"rqstItmNo": "N"})
        self.assertEqual(response.status_code, 200, response.text)
        row = response.json()["data"][0]
        self.assertEqual(row["rmnQty"], "9.0000000000001")
        self.assertIsNone(row["itmNm"])
        self.assertEqual(row["outSts"], "P")
        self.assertEqual(row["rqstItmSeq"], 1)

    def test_date_validation(self):
        for query, expected in [({"fmDt": "2026-10-31", "toDt": "2026-10-01"}, 400), ({"toDt": "9999-12-31"}, 400), ({"fmDt": "bad"}, 422)]:
            self.assertEqual(self.client.get(BASE, params=query).status_code, expected)
        self.assertEqual(self.db.connections, 0)

    def test_history_additional_fields_current_remaining_and_request_remark(self):
        from app.schemas.inaud.comm_itm_out_schema import HISTORY_EXAMPLE
        base = {"".join("_" + c if c.isupper() else c for c in key).upper(): value
                for key, value in HISTORY_EXAMPLE["data"][0].items()}
        base.update(RQST_ITM_QTY=Decimal("15.0000000000001"), RMN_QTY=Decimal("9.0000000000001"),
                    INAUD_QTY=Decimal("1.00000"), INAUD_RMK="수불 비고", RQST_ITM_RMK="청구 비고")
        self.db.cur.read_rows = [base, {**base, "RN": 2, "INSRL_NO": "O261028-0002",
                        "RQST_ITM_NO": "DO261028-0002", "INAUD_QTY": Decimal("5.00000")}]
        response = self.client.get(BASE + "/history", params={"fmDt": "2026-10-01", "toDt": "2026-10-31"})
        self.assertEqual(response.status_code, 200, response.text)
        rows = response.json()["data"]
        self.assertEqual([row["inaudQty"] for row in rows], ["1.00000", "5.00000"])
        self.assertEqual([row["rmnQty"] for row in rows], ["9.0000000000001"] * 2)
        self.assertEqual(rows[0]["rqstItmQty"], "15.0000000000001")
        self.assertEqual(rows[0]["rqstItmRmk"], "청구 비고")
        self.assertEqual(rows[0]["inaudRmk"], "수불 비고")
        self.assertEqual(rows[0]["itmGrpNm"], "완제품")
        self.assertEqual(rows[0]["rqstDt"], "2026-10-29")
        self.assertEqual(rows[0]["rqstDeptId"], "61230")
        self.assertEqual(rows[0]["rqstUsrId"], "SY")

    def test_history_old_sql_and_null_fields_remain_compatible(self):
        from app.schemas.inaud.comm_itm_out_schema import HISTORY_EXAMPLE
        added = {"rqstDt", "itmGrpNm", "rqstItmQty", "rmnQty", "rqstItmRsn", "rqstDeptId", "rqstUsrId", "rqstItmRmk"}
        base = {"".join("_" + c if c.isupper() else c for c in key).upper(): value
                for key, value in HISTORY_EXAMPLE["data"][0].items() if key not in added}
        for row in [base, {**base, **{"".join("_" + c if c.isupper() else c for c in key).upper(): None for key in added}}]:
            self.db.cur.read_rows = [row]
            response = self.client.get(BASE + "/history", params={"fmDt": "2026-10-01", "toDt": "2026-10-31"})
            self.assertEqual(response.status_code, 200, response.text)
            actual = response.json()["data"][0]
            self.assertTrue(all(key in actual and actual[key] is None for key in added))
            self.assertEqual(actual["inaudQty"], "1.00000")

    def test_business_rejections_rollback(self):
        for number, message in [(54109, "청구 잔량 초과입니다."), (54111, "출고 가능한 현재고가 부족합니다."), (54108, "존재하지 않는 상세 품목입니다."), (54110, "불출누계가 일치하지 않습니다."), (54205, "마감된 출고이력은 삭제할 수 없습니다.")]:
            self.db.cur.error = pyodbc.Error("42000", f"[SQL Server]{message} ({number})")
            response = self.client.delete(BASE + "/history", params={"insrlNo": "O", "insrlSeq": 1}) if number == 54205 else self.client.post(BASE, json=INSERT_EXAMPLE)
            self.assertEqual(response.status_code, 400, response.text)
            self.assertEqual(response.json()["detail"], message)
        self.assertEqual((self.db.commits, self.db.rollbacks), (0, 5))

    def test_system_error_is_sanitized(self):
        self.db.cur.error = pyodbc.Error("08001", "server=private; password=secret")
        response = self.client.post(BASE, json=INSERT_EXAMPLE)
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("secret", response.text)
        self.assertEqual(self.db.rollbacks, 1)

    def test_response_mismatch_missing_failure_and_late_error(self):
        for modifier in [lambda rows: [], lambda rows: [{**rows[0], "RTN_CD": "FAIL"}],
                         lambda rows: [{**rows[0], "RQST_ITM_NO": "OTHER"}],
                         lambda rows: [{**rows[0], "OUT_ITM_CNT": 1}],
                         lambda rows: [{**rows[0], "TOTAL_OUT_QTY": Decimal(99)}],
                         lambda rows: [{k: v for k, v in rows[0].items() if k != "INSRL_NO"}]]:
            self.db.cur.invalid_result = modifier
            self.assertEqual(self.client.post(BASE, json=INSERT_EXAMPLE).status_code, 500)
        self.db.cur.invalid_result = None
        self.db.cur.deferred_error = True
        self.assertEqual(self.client.post(BASE, json=INSERT_EXAMPLE).status_code, 500)
        self.assertEqual(self.db.commits, 0)
        self.assertEqual(self.db.rollbacks, 7)

    def test_row_count_and_commit_failure(self):
        self.db.cur.count_message = True
        self.assertEqual(self.client.post(BASE, json=INSERT_EXAMPLE).status_code, 200)
        self.db.commit_error = True
        self.assertEqual(self.client.post(BASE, json=INSERT_EXAMPLE).status_code, 500)
        self.assertEqual(self.db.rollbacks, 1)

    def test_cross_channel_result_rejected(self):
        self.db.cur.read_rows = [{"CHNL_CD": "OTHER", "RQST_ITM_NO": "N"}]
        self.assertEqual(self.client.get(BASE).status_code, 500)
        self.db.cur.read_rows = [{"CHNL_CD": "C250915-SY", "RQST_ITM_NO": "OTHER"}]
        self.assertEqual(self.client.get(BASE + "/detail", params={"rqstItmNo": "N"}).status_code, 500)

    def test_authentication(self):
        for invalid in [{}, {"chnlCd": "C", "usrId": None}, {"chnlCd": "C", "usrId": "x" * 21}]:
            self.user.clear()
            self.user.update(invalid)
            self.assertEqual(self.client.get(BASE).status_code, 401)
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get(BASE).status_code, (401, 403))

    def test_swagger_and_policy_not_exposed(self):
        self.assertEqual(self.client.get("/docs").status_code, 200)
        schema = self.client.get("/openapi.json").json()
        ops = [op for path, item in schema["paths"].items() if path.startswith(BASE) for op in item.values()]
        self.assertEqual(len(ops), 5)
        self.assertEqual(len({op["operationId"] for op in ops}), 5)
        for operation in ops:
            self.assertTrue(operation["security"])
            self.assertEqual(operation["tags"], ["COMM - 자재청구 출고"])
            content = operation["responses"]["200"]["content"]["application/json"]
            self.assertIn("example", content)
            self.assertIn("schema", content)
        self.assertFalse(any("negative" in key.lower() for key in schema["components"]["schemas"]["CommItmOutIssueInput"]["properties"]))
        from app.schemas.inaud.comm_itm_out_schema import CommItmOutMasterListResult, CommItmOutDetailListResult, CommItmOutHistoryListResult, CommItmOutIssueResult, CommItmOutDeleteResult
        for path, method, model in [(BASE, "get", CommItmOutMasterListResult), (BASE + "/detail", "get", CommItmOutDetailListResult),
                                     (BASE + "/history", "get", CommItmOutHistoryListResult), (BASE, "post", CommItmOutIssueResult),
                                     (BASE + "/history", "delete", CommItmOutDeleteResult)]:
            model.model_validate(schema["paths"][path][method]["responses"]["200"]["content"]["application/json"]["example"])


if __name__ == "__main__":
    unittest.main()
