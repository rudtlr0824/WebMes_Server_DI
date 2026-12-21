"""Explicit real-DB integration; only separate fixtures, final ROLLBACK, no commits.

The internal test-only call may use ALLOW_NEGATIVE_STOCK=1 for C250915-SY.
The public API always uses 0. Never modifies the preserved request.
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pyodbc
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import connection_string, get_db
from app.main import app
from app.schemas.inaud.comm_itm_out_schema import CommItmOutIssueInput, CommItmOutIssueResult
from app.schemas.inaud.comm_itm_rqst_schema import MasterInput, DetailInsert
from app.services.inaud.comm_itm_out_service import CommItmOutService
from app.services.inaud.comm_itm_rqst_service import CommItmRqstService
from verify_comm_itm_rqst_db import RollbackOnly

CHANNEL = "C250915-SY"
PRESERVED = "DO261028-0001"
BASE = "/comm/item/out"


def run():
    engine = create_engine("mssql+pyodbc://", creator=lambda: pyodbc.connect(connection_string, timeout=5, autocommit=False))
    session = Session(engine)
    proxy = RollbackOnly(session)
    prior = app.dependency_overrides.copy()
    user = {"chnlCd": CHANNEL, "usrId": "SY"}
    app.dependency_overrides[get_db] = lambda: proxy
    app.dependency_overrides[get_current_user] = lambda: user
    client = TestClient(app, raise_server_exceptions=False)
    result = {"mode": "rollback_only", "business_commits": 0, "checks": [], "limitations": []}

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        result["checks"].append(name)

    def call(method, path="", payload=None, query=None, status=200):
        response = client.request(method, BASE + path, json=payload, params=query)
        if response.status_code != status:
            raise AssertionError(f"{method} {path}: HTTP {response.status_code}, expected {status}")
        return response.json()

    def stock():
        rows = session.execute(text("SELECT ITM_CD, ITM_QTY FROM dbo.TB_INVT_DLY_STK WHERE CHNL_CD=:c AND AREA_CD='001' AND ITM_CD IN ('PRD-PRS-001','PRD-PRS-002') ORDER BY ITM_CD"), {"c": CHANNEL}).all()
        return {row[0]: row[1] for row in rows}

    def protected():
        return [list(session.execute(text(sql), {"c": CHANNEL, "n": PRESERVED}).mappings()) for sql in (
            "SELECT * FROM dbo.TB_COMM_ITM_RQST WHERE CHNL_CD=:c AND RQST_ITM_NO=:n",
            "SELECT * FROM dbo.TB_COMM_ITM_RQST_DTL WHERE CHNL_CD=:c AND RQST_ITM_NO=:n ORDER BY RQST_ITM_SEQ",
        )]

    def fixture():
        master = MasterInput(rqstDt="2099-12-30", rqstDeptId="61230", rqstUsrId="SY")
        number = CommItmRqstService.write(db=proxy, channel=CHANNEL, user="SY", action="insert", values=master.model_dump()).rqstItmNo
        check("separate_request_number", number != PRESERVED)
        for code in ("PRD-PRS-001", "PRD-PRS-002"):
            detail = DetailInsert(rqstItmNo=number, rqstItmCd=code, rqstItmQty=10, rqstItmRsn="rollback-only issue validation")
            CommItmRqstService.write(db=proxy, channel=CHANNEL, user="SY", action="detail_insert", values=detail.model_dump())
        return number

    def payload(number, quantities=(2, 1)):
        return CommItmOutIssueInput(rqstItmNo=number, inaudDt="2099-12-30", locCd="100",
                          items=[{"rqstItmSeq": i + 1, "outQty": quantity} for i, quantity in enumerate(quantities)])

    def internal_issue(value):
        # This path is only in this explicit rollback test script, never a public route.
        params = {"CHNL_CD": CHANNEL, "RQST_ITM_NO": value.rqstItmNo, "INAUD_DT": value.inaudDt,
                  "LOC_CD": value.locCd, "ITEMS_XML": CommItmOutService.items_xml(value.items), "LOGIN_USR_ID": "SY", "ALLOW_NEGATIVE_STOCK": 1}
        return CommItmOutService._write(db=proxy, suffix="INSERT", params=params, response_type=CommItmOutIssueResult, payload=value)

    try:
        check("database_is_KSTD", session.execute(text("SELECT DB_NAME()")).scalar() == "KSTD")
        before_protected, before_stock = protected(), stock()
        check("preserved_request_exists", len(before_protected[0]) == 1)
        rows = call("GET", query={"search": PRESERVED})["data"]
        check("real_master_query", any(row["rqstItmNo"] == PRESERVED for row in rows))
        check("real_period_query", all("2026-10-01" <= row["rqstDt"] <= "2026-10-31" for row in call("GET", query={"fmDt": "2026-10-01", "toDt": "2026-10-31", "search": PRESERVED})["data"]))
        check("real_detail_query", bool(call("GET", "/detail", query={"rqstItmNo": PRESERVED})["data"]))
        call("GET", "/history", query={"rqstItmNo": PRESERVED})
        session.rollback()

        number = fixture()
        original_stock = stock()
        # Verify the public stock policy; no bypass is available on this endpoint.
        enough = all((original_stock.get(code) or 0) >= quantity for code, quantity in zip(("PRD-PRS-001", "PRD-PRS-002"), (2, 1)))
        response = call("POST", payload=payload(number).model_dump(mode="json"), status=200 if enough else 400)
        check("public_api_stock_policy", bool(response))
        result["public_stock_sufficient"] = enough
        session.rollback()

        number = fixture()
        original_stock = stock()
        out = internal_issue(payload(number))
        check("multi_item_one_issue_number", out.outItmCnt == 2 and out.totalOutQty == 3)
        history = call("GET", "/history", query={"rqstItmNo": number})["data"]
        check("real_history_and_linkage", len(history) == 2 and all(row["insrlNo"] == out.insrlNo for row in history))
        changed_stock = stock()
        check("stock_decrement_by_trigger", all(changed_stock[code] == (original_stock.get(code) or 0) - quantity for code, quantity in zip(("PRD-PRS-001", "PRD-PRS-002"), (2, 1))))
        details = call("GET", "/detail", query={"rqstItmNo": number})["data"]
        check("partial_issue_remaining_status", [(Decimal(row["outQty"]), Decimal(row["rmnQty"]), row["outSts"], row["outPossFlg"]) for row in details] == [(Decimal(2), Decimal(8), "P", "Y"), (Decimal(1), Decimal(9), "P", "Y")])
        stored = session.execute(text("SELECT RQST_OUT_QTY FROM dbo.TB_COMM_ITM_RQST_DTL WHERE CHNL_CD=:c AND RQST_ITM_NO=:n ORDER BY RQST_ITM_SEQ"), {"c": CHANNEL, "n": number}).scalars().all()
        check("stored_request_out_totals", stored == [2, 1])

        # A second round is a distinct issue number and separate history row.
        another = internal_issue(payload(number, (1,)))
        check("second_issue_round_separate_number", another.insrlNo != out.insrlNo)
        check("history_keeps_each_round", len(call("GET", "/history", query={"rqstItmNo": number})["data"]) == 3)
        single = call("DELETE", "/history", query={"insrlNo": another.insrlNo, "insrlSeq": 1})
        check("single_issue_last_detail_deletes_master", single["delMastCnt"] == 1)
        first = call("DELETE", "/history", query={"insrlNo": out.insrlNo, "insrlSeq": history[0]["insrlSeq"]})
        check("delete_one_detail_keeps_master", first["delMastCnt"] == 0)
        last = call("DELETE", "/history", query={"insrlNo": out.insrlNo, "insrlSeq": history[1]["insrlSeq"]})
        check("delete_last_detail_deletes_master", last["delMastCnt"] == 1)
        restored = stock()
        check("stock_quantities_restored_by_trigger", all(restored.get(code, 0) == (original_stock.get(code) or 0) for code in ("PRD-PRS-001", "PRD-PRS-002")))
        check("history_empty_after_delete", call("GET", "/history", query={"rqstItmNo": number})["data"] == [])
        details = call("GET", "/detail", query={"rqstItmNo": number})["data"]
        check("remaining_and_status_restored", all(Decimal(row["outQty"]) == 0 and Decimal(row["rmnQty"]) == 10 and row["outSts"] == "N" for row in details))
        session.rollback()

        # Invalid sequence is a business error and must roll back temporary master/details.
        number = fixture()
        call("POST", payload={"rqstItmNo": number, "inaudDt": "2099-12-30", "locCd": "100", "items": [{"rqstItmSeq": 999, "outQty": 1}]}, status=400)
        check("invalid_sequence_full_rollback", call("GET", "/detail", query={"rqstItmNo": number})["data"] == [])
        session.rollback()
        number = fixture()
        call("POST", payload=payload(number, (11,)).model_dump(mode="json"), status=400)
        check("over_remaining_rejected", call("GET", "/detail", query={"rqstItmNo": number})["data"] == [])
        session.rollback()
        user["chnlCd"] = "COMM-OUT-NONEXISTENT-CHANNEL"
        check("other_channel_read_hidden", call("GET", "/detail", query={"rqstItmNo": PRESERVED})["data"] == [])
        call("POST", payload=payload(PRESERVED, (1,)).model_dump(mode="json"), status=400)
        check("other_channel_issue_rejected", True)
        user["chnlCd"] = CHANNEL
        session.rollback()
        # Stage a closed detail only on a separate, rollback-only issue fixture.
        number = fixture()
        closed = internal_issue(payload(number, (1,)))
        session.execute(text("UPDATE dbo.TB_INAUD_DTL SET CLZ_FLG='Y' WHERE CHNL_CD=:c AND INSRL_NO=:n AND INSRL_SEQ=1"), {"c": CHANNEL, "n": closed.insrlNo})
        call("DELETE", "/history", query={"insrlNo": closed.insrlNo, "insrlSeq": 1}, status=400)
        check("closed_detail_delete_blocked", True)
        session.rollback()
        # Known SQL finding: early THROW attempts rollback to an uncreated savepoint.
        call("DELETE", "/history", query={"insrlNo": "NO-SUCH-ISSUE", "insrlSeq": 1}, status=500)
        result["sql_findings"] = ["missing delete target yields SQL 6401 / HTTP 500 before savepoint exists"]
        session.rollback()
        check("preserved_request_unchanged", protected() == before_protected)
        check("all_stock_rows_restored_after_rollback", stock() == before_stock)
        result["commit_boundaries_intercepted"] = proxy.commit_requests
        result["status"] = "passed"
        result["limitations"] = ["physical commit not performed", "authentication overridden", "master-close timestamp guard reviewed but not staged", "see separate concurrency runner"]
    finally:
        session.rollback()
        session.close()
        client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(prior)
        engine.dispose()
    return result


if __name__ == "__main__":
    data = run()
    Path("docs/comm_item_out_integration.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(data, ensure_ascii=True))
