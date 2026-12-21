from copy import deepcopy
from decimal import Decimal
import json
import unittest

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from app.schemas.sal.clt_bil_ins_schema import CltBilInsReq
from app.schemas.sal.clt_bil_upd_schema import CltBilUpdReq
from test_clt_bil_ins_api import FakeDb
from test_clt_bil_list_api import FakeDb as QueryDb


class CollectionDiscountTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: {"chnlCd": "C250915-SY", "usrId": "SY"}
        self.client = TestClient(app, raise_server_exceptions=False)
        self.base = {"areaCd": "100", "cltBilDt": "2026-10-21", "cltCoCd": "PRS-C001",
                     "details": [{"slRlseNo": "SO-1", "cltAmt": "1000.001", "cltRmk": "한글 비고"},
                                 {"slRlseNo": "SO-2", "cltAmt": "2000.002"}]}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def request(self, update=False, **changes):
        body = deepcopy(self.base)
        if update:
            del body["cltCoCd"]
            body["cltBilNo"] = "AP261021-0001"
        body.update(changes)
        return self.client.request("PUT" if update else "POST", "/sal/clt/bil/update" if update else "/sal/clt/bil/insert", json=body)

    def set_result(self, update=False):
        self.db = FakeDb()
        self.db.cur.columns = ["RTN_CD", "CLT_BIL_NO", "CHNL_CD", "AREA_CD", "CLT_CO_CD", "CLT_AMT", "DTL_CNT",
                               "CLT_BIL_CD", "CLT_DC_RT", "CLT_DC_AMT", "SETTLE_AMT", "LOSS_FLG"]
        # Deliberately independent DB totals prove the API does not recalculate.
        self.db.cur.row = ("OK", "AP261021-0001", "C250915-SY", "100", "PRS-C001", Decimal("3000.003"), 2,
                           "DEPOSIT", Decimal("10.123"), Decimal("303.690"), Decimal("3303.693"), "Y")
        if update:
            self.db.cur.columns += ["INS_CNT", "UPD_CNT", "DEL_CNT"]
            self.db.cur.row += (1, 1, 1)
        self.db.cur.description = [(name,) for name in self.db.cur.columns]

    def test_old_requests_defaults_insert_and_update(self):
        for update, expected in [(False, (None, Decimal("0"), "N")), (True, (None, None, None))]:
            self.set_result(update)
            response = self.request(update)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(self.db.cur.calls[0][1][-3:], expected)

    def test_zero_ten_percent_and_loss_flags(self):
        for update in [False, True]:
            for rate, flag in [(0, "N"), (10, "Y"), ("100.000", "N"), ("0.001", "Y")]:
                with self.subTest(update=update, rate=rate, flag=flag):
                    self.set_result(update)
                    response = self.request(update, cltDcRt=rate, lossFlg=flag, cltBilCd="DEPOSIT", cltCd="CASH", bankAcctNm="한글 계좌")
                    self.assertEqual(response.status_code, 200)
                    sql, params = self.db.cur.calls[0]
                    self.assertEqual(params[-3:], ("DEPOSIT", Decimal(str(rate)), flag))
                    self.assertEqual(params[6], "CASH")
                    self.assertEqual(params[8], "한글 계좌")
                    self.assertIn("@CLT_BIL_CD = ?", sql)
                    self.assertEqual(json.loads(params[4])[0]["cltAmt"], "1000.001")
                    self.assertEqual(response.json()["cltDcRt"], "10.123")
                    self.assertEqual(response.json()["cltDcAmt"], "303.690")
                    self.assertEqual(response.json()["settleAmt"], "3303.693")
                    self.assertEqual(response.json()["cltAmt"], "3000.003")
                    if update:
                        self.assertEqual([response.json()[key] for key in ["insCnt", "updCnt", "delCnt"]], [1, 1, 1])

    def test_update_null_zero_empty_distinction(self):
        for values in [(None, None, None), ("", 0, "N"), ("NEW", "10.001", "Y")]:
            self.set_result(True)
            code, rate, flag = values
            self.assertEqual(self.request(True, cltBilCd=code, cltDcRt=rate, lossFlg=flag).status_code, 200)
            self.assertEqual(self.db.cur.calls[0][1][-3:], (code, None if rate is None else Decimal(str(rate)), flag))

    def test_insert_null_loss_is_n(self):
        self.assertEqual(self.request(lossFlg=None).status_code, 200)
        self.assertEqual(self.db.cur.calls[0][1][-1], "N")

    def test_deposit_code_length_boundary_and_null_empty_compatibility(self):
        for update in [False, True]:
            for value in [None, "", "1234567890"]:
                with self.subTest(update=update, value=value):
                    self.set_result(update)
                    self.assertEqual(self.request(update, cltBilCd=value).status_code, 200)
                    self.assertEqual(self.db.cur.calls[0][1][-3], value)
            self.set_result(update)
            self.assertEqual(self.request(update, cltBilCd="12345678901").status_code, 422)
            self.assertEqual(self.db.cur.calls, [])
        schema = app.openapi()
        for name in ["CltBilInsReq", "CltBilUpdReq"]:
            variants = schema["components"]["schemas"][name]["properties"]["cltBilCd"]["anyOf"]
            self.assertEqual(next(item for item in variants if item["type"] == "string")["maxLength"], 10)

    def test_query_column_contracts_and_response_fields(self):
        import ast
        from pathlib import Path
        from app.schemas.sal.clt_bil_mst_schema import CltBilMstItem
        from app.schemas.sal.clt_bil_list_schema import CltBilListItem
        from app.schemas.sal.clt_bil_dtl_schema import CltBilDtlItem, CltBilDtlResponse

        # Explicit SQL-to-API contract: legacy fields and new discount fields together.
        mst = "RN:rn SL_RLSE_NO:slRlseNo SL_RLSE_DT:slRlseDt CO_NO:coNo CO_NM:coNm SUPPLY_AMT:supplyAmt TAX_AMT:taxAmt SL_AMT:slAmt CLT_AMT:cltAmt RMN_AMT:rmnAmt CLT_ST:cltSt CLT_DC_AMT:cltDcAmt SETTLE_AMT:settleAmt"
        listing = "RN:rn CLT_BIL_NO:cltBilNo CLT_BIL_DT:cltBilDt AREA_CD:areaCd CO_NO:coNo CO_NM:coNm CLT_CD:cltCd BANK_ACCT_CD:bankAcctCd BANK_ACCT_NM:bankAcctNm CLT_USR_NM:cltUsrNm CLT_AMT:cltAmt DTL_CNT:dtlCnt DTL_CLT_AMT:dtlCltAmt BIL_RMK:bilRmk CRE_USR_ID:creUsrId CRE_DT:creDt UPD_USR_ID:updUsrId UPD_DT:updDt CLT_BIL_CD:cltBilCd CLT_DC_RT:cltDcRt CLT_DC_AMT:cltDcAmt LOSS_FLG:lossFlg SETTLE_AMT:settleAmt DTL_DC_AMT:dtlDcAmt"
        master = "CLT_BIL_NO:cltBilNo CLT_BIL_DT:cltBilDt AREA_CD:areaCd CO_NO:coNo CO_NM:coNm CLT_CD:cltCd BANK_ACCT_CD:bankAcctCd BANK_ACCT_NM:bankAcctNm CLT_USR_NM:cltUsrNm MST_CLT_AMT:mstCltAmt BIL_RMK:bilRmk CRE_USR_ID:creUsrId CRE_DT:creDt UPD_USR_ID:updUsrId UPD_DT:updDt CLT_BIL_CD:cltBilCd CLT_DC_RT:cltDcRt MST_CLT_DC_AMT:mstCltDcAmt LOSS_FLG:lossFlg MST_SETTLE_AMT:mstSettleAmt"
        detail = "RN:rn CLT_BIL_SEQ:cltBilSeq SL_RLSE_NO:slRlseNo SL_RLSE_DT:slRlseDt SUPPLY_AMT:supplyAmt TAX_AMT:taxAmt SL_AMT:slAmt CLT_AMT:cltAmt CLT_RMK:cltRmk TOTAL_CLT_AMT:totalCltAmt OTHER_CLT_AMT:otherCltAmt RMN_AMT:rmnAmt MAX_EDIT_AMT:maxEditAmt CLT_DC_AMT:cltDcAmt SETTLE_AMT:settleAmt TOTAL_DC_AMT:totalDcAmt OTHER_DC_AMT:otherDcAmt TOTAL_SETTLE_AMT:totalSettleAmt"
        for filename, model, contract, count, extra in [
            ("mst", CltBilMstItem, mst, 13, set()),
            ("list", CltBilListItem, listing, 24, set()),
            ("dtl", CltBilDtlResponse, master, 20, {"details"}),
            ("dtl", CltBilDtlItem, detail, 18, set()),
        ]:
            expected = {field: column for column, field in (pair.split(":") for pair in contract.split())}
            tree = ast.parse(Path(f"app/services/sal/clt_bil_{filename}_service.py").read_text(encoding="utf-8"))
            constructor = next(node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == model.__name__)
            actual = {}
            for keyword in constructor.keywords:
                columns = {node.args[0].value for node in ast.walk(keyword.value)
                           if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                           and node.func.attr == "get" and node.args and isinstance(node.args[0], ast.Constant)}
                if keyword.arg not in extra:
                    self.assertEqual(len(columns), 1)
                    actual[keyword.arg] = columns.pop()
            self.assertEqual(len(expected), count)
            self.assertEqual(actual, expected)
            self.assertEqual(set(model.model_fields), set(expected) | extra)
        self.assertEqual(len(master.split()) + len(detail.split()), 38)

    def test_invalid_discount_and_loss_do_not_query(self):
        for update in [False, True]:
            for rate in [-1, "100.001", "1.2345", "1.0000", "bad", "NaN", "Infinity"]:
                with self.subTest(rate=rate, update=update):
                    self.assertEqual(self.request(update, cltDcRt=rate).status_code, 422)
            for flag in ["y", "n", "", "YES", 1]:
                self.assertEqual(self.request(update, lossFlg=flag).status_code, 422)
        self.assertEqual(self.db.cur.calls, [])

    def test_computed_amounts_rejected_in_master_and_details(self):
        for update in [False, True]:
            for field in ["cltDcAmt", "mstCltDcAmt", "settleAmt", "cltAmt"]:
                self.assertEqual(self.request(update, **{field: 100}).status_code, 422)
            details = deepcopy(self.base["details"])
            details[0]["cltDcAmt"] = 1
            self.assertEqual(self.request(update, details=details).status_code, 422)
        self.assertEqual(self.db.cur.calls, [])

    def test_mst_discount_complete_and_null_discount_zero(self):
        self.db = QueryDb()
        self.db.rows = [{"RN": 1, "SL_RLSE_NO": "SO-1", "SL_AMT": Decimal("5000000"),
                         "CLT_AMT": Decimal("4500000"), "CLT_DC_AMT": Decimal("500000"),
                         "SETTLE_AMT": Decimal("5000000"), "RMN_AMT": Decimal("0"), "CLT_ST": "수금완료"}]
        response = self.client.get("/sal/clt/bil/mst/list", params={"fmDt": "2026-01-01", "toDt": "2026-12-31"})
        self.assertEqual(response.status_code, 200)
        item = response.json()["items"][0]
        self.assertEqual([item[key] for key in ["slAmt", "cltAmt", "cltDcAmt", "settleAmt", "rmnAmt", "cltSt"]],
                         ["5000000", "4500000", "500000", "5000000", "0", "수금완료"])
        self.db.rows[0]["CLT_DC_AMT"] = None
        self.assertEqual(self.client.get("/sal/clt/bil/mst/list", params={"fmDt": "2026-01-01", "toDt": "2026-12-31"}).json()["items"][0]["cltDcAmt"], "0")

    def test_list_discount_mapping_and_null_zero(self):
        self.db = QueryDb()
        self.db.rows = [{"RN": 1, "CLT_CD": "CASH", "CLT_BIL_CD": "BANK", "BANK_ACCT_NM": "계좌",
                         "CLT_AMT": Decimal("3000.003"), "CLT_DC_RT": Decimal("10"), "CLT_DC_AMT": Decimal("300"),
                         "DTL_DC_AMT": None, "SETTLE_AMT": Decimal("3300.003"), "LOSS_FLG": "Y"}]
        response = self.client.get("/sal/clt/bil/list", params={"fmDt": "2026-01-01", "toDt": "2026-12-31"})
        item = response.json()["items"][0]
        self.assertEqual([item[key] for key in ["cltCd", "cltBilCd", "bankAcctNm", "cltDcRt", "cltDcAmt", "dtlDcAmt", "settleAmt", "lossFlg"]],
                         ["CASH", "BANK", "계좌", "10", "300", "0", "3300.003", "Y"])

    def test_detail_master_and_detail_discount_mapping(self):
        self.db = QueryDb()
        self.db.rows = [{"CLT_BIL_NO": "AP-1", "CLT_BIL_SEQ": Decimal("7"), "SL_RLSE_NO": "SO-1",
                         "CLT_BIL_CD": "BANK", "CLT_DC_RT": Decimal("10"), "MST_CLT_DC_AMT": Decimal("300"),
                         "MST_SETTLE_AMT": Decimal("3300"), "LOSS_FLG": "N", "CLT_DC_AMT": Decimal("100"),
                         "SETTLE_AMT": Decimal("1100"), "TOTAL_DC_AMT": Decimal("400"), "OTHER_DC_AMT": Decimal("300"),
                         "TOTAL_SETTLE_AMT": Decimal("4400"), "MAX_EDIT_AMT": Decimal("8000"), "RMN_AMT": Decimal("6900")}]
        body = self.client.get("/sal/clt/bil/detail/AP-1", params={"areaCd": "100"}).json()
        self.assertEqual([body[key] for key in ["cltBilCd", "cltDcRt", "mstCltDcAmt", "mstSettleAmt", "lossFlg"]], ["BANK", "10", "300", "3300", "N"])
        self.assertEqual([body["details"][0][key] for key in ["cltBilSeq", "cltDcAmt", "settleAmt", "totalDcAmt", "otherDcAmt", "totalSettleAmt", "maxEditAmt", "rmnAmt"]],
                         ["7", "100", "1100", "400", "300", "4400", "8000", "6900"])
        for key in ["MST_CLT_DC_AMT", "CLT_DC_AMT", "TOTAL_DC_AMT", "OTHER_DC_AMT"]:
            self.db.rows[0][key] = None
        body = self.client.get("/sal/clt/bil/detail/AP-1", params={"areaCd": "100"}).json()
        self.assertEqual(body["mstCltDcAmt"], "0")
        self.assertEqual([body["details"][0][key] for key in ["cltDcAmt", "totalDcAmt", "otherDcAmt"]], ["0", "0", "0"])

    def test_swagger_examples_are_valid_and_new_fields_documented(self):
        schema = app.openapi()
        for path, method, model in [("/sal/clt/bil/insert", "post", CltBilInsReq), ("/sal/clt/bil/update", "put", CltBilUpdReq)]:
            examples = schema["paths"][path][method]["requestBody"]["content"]["application/json"]["examples"]
            self.assertGreaterEqual(len(examples), 3)
            for example in examples.values():
                model.model_validate(example["value"])
            props = schema["components"]["schemas"][model.__name__]["properties"]
            for field in ["cltBilCd", "cltDcRt", "lossFlg"]:
                self.assertTrue(props[field]["description"])
