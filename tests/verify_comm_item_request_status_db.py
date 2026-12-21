"""Explicit real API verification using read-only DB queries; no business writes."""
import hashlib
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
from app.schemas.inaud.comm_itm_rqst_status_schema import CommItmRqstStatusResponse
from app.services.inaud.comm_itm_rqst_service import camel

URL = "/comm/item/request/status"


def run():
    engine = create_engine("mssql+pyodbc://", creator=lambda: pyodbc.connect(connection_string, timeout=5, autocommit=False))
    prior = app.dependency_overrides.copy()
    user = {"chnlCd": "C250915-SY", "usrId": "SY"}
    checks = []
    sample = []

    def check(name, value):
        if not value:
            raise AssertionError(name)
        checks.append(name)

    try:
        with Session(engine) as session:
            check("database_is_KSTD", session.execute(text("SELECT DB_NAME()")).scalar() == "KSTD")

            def snapshot():
                return [list(session.execute(text(sql)).mappings()) for sql in (
                    "SELECT * FROM dbo.TB_COMM_ITM_RQST WHERE CHNL_CD='C250915-SY' AND RQST_ITM_NO='DO261028-0001'",
                    "SELECT * FROM dbo.TB_COMM_ITM_RQST_DTL WHERE CHNL_CD='C250915-SY' AND RQST_ITM_NO='DO261028-0001' ORDER BY RQST_ITM_SEQ",
                )]

            original = snapshot()
            app.dependency_overrides[get_db] = lambda: session
            app.dependency_overrides[get_current_user] = lambda: user
            with TestClient(app, raise_server_exceptions=False) as client:
                for label, params in [
                    ("all_dates", {}), ("period", {"fmDt": "2026-10-01", "toDt": "2026-10-31"}),
                    ("start_only", {"fmDt": "2026-10-01"}), ("end_only", {"toDt": "2026-10-31"}),
                    ("inclusive_same_day", {"fmDt": "2026-10-29", "toDt": "2026-10-29"}),
                    ("outside_period_empty", {"fmDt": "2099-01-01", "toDt": "2099-01-02"}),
                ]:
                    response = client.get(URL, params=params)
                    check(label + "_http_200", response.status_code == 200)
                    raw = session.execute(text("EXEC dbo.SP_COMM_ITM_RQST_STATUS_LIST @CHNL_CD=:c, @FM_DT=:f, @TO_DT=:t"),
                                          {"c": user["chnlCd"], "f": params.get("fmDt"), "t": params.get("toDt")}).mappings().all()
                    expected = CommItmRqstStatusResponse(data=[{camel(k): v for k, v in row.items()} for row in raw]).model_dump(mode="json")
                    check(label + "_matches_actual_procedure", response.json() == expected)
                    if label == "all_dates":
                        fixture = [row for row in response.json()["data"] if row["rqstItmNo"] == "DO261028-0001"]
                        sample = fixture
                        check("two_unissued_details_preserved", len(fixture) == 2)
                        check("unissued_keys_null_and_quantity_zero", all(row["insrlNo"] is None and row["insrlSeq"] is None and Decimal(row["inaudQty"]) == 0 for row in fixture))
                        check("unissued_remaining_equals_request", all(Decimal(row["rmnQty"]) == Decimal(row["rqstItmQty"]) for row in fixture))
                user["chnlCd"] = "COMM-STATUS-NONEXISTENT-CHANNEL"
                response = client.get(URL, params={"chnlCd": "C250915-SY"})
                check("other_channel_cannot_select_fixture", response.status_code == 200 and response.json()["data"] == [])
                user["chnlCd"] = "C250915-SY"
                check("reversed_dates_400", client.get(URL, params={"fmDt": "2026-10-31", "toDt": "2026-10-01"}).status_code == 400)
            check("preserved_request_unchanged", snapshot() == original)
            definition = session.execute(text("SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.SP_COMM_ITM_RQST_STATUS_LIST'))")).scalar()
            baseline = json.loads(Path("docs/comm_item_request_status_db.json").read_text(encoding="utf-8"))["definition_sha256"]
            check("procedure_unchanged", hashlib.sha256(definition.encode()).hexdigest() == baseline)
            session.rollback()
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(prior)
        engine.dispose()
    return {"status": "passed", "mode": "read_only", "business_writes": 0, "checks": checks,
            "fixture_response_example": {"rtnCd": "OK", "rtnMsg": "조회 성공", "data": sample},
            "limitations": ["authentication overridden for DB API checks", "issued-round and mixed scenarios covered by Mock; preserved live fixture has no issue history"]}


if __name__ == "__main__":
    result = run()
    Path("docs/comm_item_request_status_integration.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "fixture_response_example"}))
