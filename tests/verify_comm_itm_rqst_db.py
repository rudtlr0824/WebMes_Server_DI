"""Explicit integration runner; all temporary business writes are rolled back.

Runs the real API/service with authentication overridden, never edits the preserved
request, never changes RQST_OUT_QTY, never commits business data.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
import pyodbc

from app.core.dependencies import get_current_user
from app.db.session import connection_string, get_db
from app.main import app

BASE = "/comm/item/request"
CHANNEL = "C250915-SY"
PRESERVED = "DO261028-0001"
MASTER = {"rqstDt": "2099-12-30", "rqstDeptId": "61230", "rqstUsrId": "SY"}
ITEM = {"rqstItmCd": "PRD-PRS-001", "rqstItmQty": "2.1234567890123", "rqstItmRsn": "API rollback validation", "rqstItmRmk": "temporary transaction only"}


class RollbackOnly:
    def __init__(self, session):
        self.session = session
        self.commit_requests = 0

    def connection(self):
        return self.session.connection()

    def commit(self):
        # The service reached its commit boundary; keep this test transaction open.
        assert self.session.execute(text("SELECT @@TRANCOUNT")).scalar() > 0
        self.commit_requests += 1

    def rollback(self):
        self.session.rollback()


def run():
    engine = create_engine("mssql+pyodbc://", creator=lambda: pyodbc.connect(connection_string, timeout=5, autocommit=False))
    output = {"mode": "rollback_only", "checks": [], "business_commits": 0}
    previous = app.dependency_overrides.copy()
    user = {"chnlCd": CHANNEL, "usrId": "SY"}
    client = TestClient(app, raise_server_exceptions=False)
    session = Session(engine)
    proxy = RollbackOnly(session)
    app.dependency_overrides[get_db] = lambda: proxy
    app.dependency_overrides[get_current_user] = lambda: user

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        output["checks"].append(name)

    def call(method, path="", payload=None, query=None, status=200):
        response = client.request(method, BASE + path, json=payload, params=query)
        if response.status_code != status:
            # Do not print driver/system errors or full business data.
            raise AssertionError(f"{method} {path}: HTTP {response.status_code}, expected {status}")
        return response.json()

    def snapshot():
        return [list(session.execute(text(sql), {"c": CHANNEL, "n": PRESERVED}).mappings()) for sql in (
            "SELECT * FROM dbo.TB_COMM_ITM_RQST WHERE CHNL_CD=:c AND RQST_ITM_NO=:n",
            "SELECT * FROM dbo.TB_COMM_ITM_RQST_DTL WHERE CHNL_CD=:c AND RQST_ITM_NO=:n ORDER BY RQST_ITM_SEQ",
        )]

    try:
        check("database_is_KSTD", session.execute(text("SELECT DB_NAME()")).scalar() == "KSTD")
        before = snapshot()
        check("preserved_master_exists", len(before[0]) == 1)
        masters = call("GET", query={"search": PRESERVED})["data"]
        details = call("GET", "/detail", query={"rqstItmNo": PRESERVED})["data"]
        check("real_master_list", any(row["rqstItmNo"] == PRESERVED for row in masters))
        check("real_detail_list", len(details) == len(before[1]))
        check("read_decimal_json", all(isinstance(row["rqstItmQty"], (str, type(None))) for row in details))

        number = call("POST", payload=MASTER)["rqstItmNo"]
        check("separate_generated_number", number != PRESERVED and number.startswith("DO991230-"))
        one = call("POST", "/detail", {**ITEM, "rqstItmNo": number})["rqstItmSeq"]
        two = call("POST", "/detail", {**ITEM, "rqstItmNo": number})["rqstItmSeq"]
        check("real_detail_insert_and_sequence", one != two)
        call("PUT", payload={**MASTER, "rqstItmNo": number, "rqstDt": "2099-12-29"})
        call("PUT", "/detail", {**ITEM, "rqstItmNo": number, "rqstItmSeq": one, "rqstItmQty": "4.0000000000001"})
        changed = call("GET", "/detail", query={"rqstItmNo": number})["data"]
        check("real_detail_update_precision", changed[0]["rqstItmQty"] == "4.0000000000001")
        check("initial_out_zero", all(row["rqstOutQty"] == 0 for row in changed))
        call("DELETE", "/detail", query={"rqstItmNo": number, "rqstItmSeq": two})
        deleted = call("DELETE", query={"rqstItmNo": number})
        check("real_detail_and_master_delete", deleted["delDtlCnt"] == 1)
        check("master_deleted_in_transaction", not call("GET", query={"search": number})["data"])
        session.rollback()

        batch = call("POST", "/batch", {**MASTER, "rqstItmNo": None, "insertItems": [ITEM, ITEM, ITEM]})
        number = batch["rqstItmNo"]
        sequences = [row["rqstItmSeq"] for row in batch["insertedItems"]]
        check("real_batch_new", len(set(sequences)) == 3)
        batch = call("POST", "/batch", {**MASTER, "rqstItmNo": number,
            "deleteItems": [{"rqstItmSeq": sequences[1]}],
            "updateItems": [{**ITEM, "rqstItmSeq": sequences[0], "rqstItmQty": "7"}],
            "insertItems": [ITEM]})
        changed = call("GET", "/detail", query={"rqstItmNo": number})["data"]
        check("real_batch_update_add_delete", len(changed) == 3 and sequences[1] not in [row["rqstItmSeq"] for row in changed])
        untouched = next(row for row in changed if row["rqstItmSeq"] == sequences[2])
        check("untouched_row_preserved", untouched["rqstItmQty"] == ITEM["rqstItmQty"])

        user["chnlCd"] = "COMM-API-NONEXISTENT-CHANNEL"
        check("other_channel_hidden", not call("GET", "/detail", query={"rqstItmNo": number})["data"])
        # A failed cross-channel mutation must roll back the complete test transaction.
        call("PUT", "/detail", {**ITEM, "rqstItmNo": number, "rqstItmSeq": sequences[0]}, status=400)
        user["chnlCd"] = CHANNEL
        check("cross_channel_mutation_denied_and_rolled_back", not call("GET", query={"search": number})["data"])
        session.rollback()

        new = call("POST", "/batch", {**MASTER, "insertItems": [ITEM, ITEM]})
        number = new["rqstItmNo"]
        call("POST", "/batch", {**MASTER, "rqstItmNo": number,
            "deleteItems": [{"rqstItmSeq": new["insertedItems"][0]["rqstItmSeq"]}],
            "updateItems": [{**ITEM, "rqstItmSeq": 999}]}, status=400)
        check("batch_error_full_rollback", not call("GET", query={"search": number})["data"])
        check("batch_error_details_rolled_back", not call("GET", "/detail", query={"rqstItmNo": number})["data"])
        check("preserved_fixture_unchanged", snapshot() == before)
        output["commit_boundaries_intercepted"] = proxy.commit_requests
        output["status"] = "passed"
    finally:
        session.rollback()
        session.close()
        client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
        engine.dispose()
    return output


if __name__ == "__main__":
    result = run()
    Path("docs/comm_item_request_integration.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=True))
