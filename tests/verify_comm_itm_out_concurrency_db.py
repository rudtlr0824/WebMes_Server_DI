"""Real two-connection lock probes; all fixtures and issues are rolled back."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pyodbc
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.exception_handlers import extract_business_error_message
from app.db.session import connection_string
from app.schemas.inaud.comm_itm_out_schema import CommItmOutIssueInput, CommItmOutIssueResult
from app.schemas.inaud.comm_itm_rqst_schema import MasterInput, DetailInsert
from app.services.inaud.comm_itm_out_service import CommItmOutService
from app.services.inaud.comm_itm_rqst_service import CommItmRqstService
from verify_comm_itm_rqst_db import RollbackOnly


def run():
    def connect():
        conn = pyodbc.connect(connection_string, timeout=5, autocommit=False)
        conn.timeout = 15
        return conn

    engine = create_engine("mssql+pyodbc://", creator=connect)
    checks = []
    outcomes = {}
    try:
        for operation in ("insert", "delete"):
            with Session(engine) as owner:
                assert owner.execute(text("SELECT DB_NAME()")).scalar() == "KSTD"
                db = RollbackOnly(owner)
                master = MasterInput(rqstDt="2099-12-29", rqstDeptId="61230", rqstUsrId="SY")
                number = CommItmRqstService.write(db=db, channel="C250915-SY", user="SY", action="insert", values=master.model_dump()).rqstItmNo
                detail = DetailInsert(rqstItmNo=number, rqstItmCd="PRD-PRS-001", rqstItmQty=10)
                CommItmRqstService.write(db=db, channel="C250915-SY", user="SY", action="detail_insert", values=detail.model_dump())
                payload = CommItmOutIssueInput(rqstItmNo=number, inaudDt="2099-12-29", locCd="100", items=[{"rqstItmSeq": 1, "outQty": 1}])
                params = {"CHNL_CD": "C250915-SY", "RQST_ITM_NO": number, "INAUD_DT": payload.inaudDt, "LOC_CD": "100",
                          "ITEMS_XML": CommItmOutService.items_xml(payload.items), "LOGIN_USR_ID": "SY", "ALLOW_NEGATIVE_STOCK": 1}
                issued = CommItmOutService._write(db=db, suffix="INSERT", params=params, response_type=CommItmOutIssueResult, payload=payload)
                again = CommItmOutService._write(db=db, suffix="INSERT", params=params, response_type=CommItmOutIssueResult, payload=payload)
                assert issued.insrlNo != again.insrlNo
                checks.append("identical_request_not_idempotent_" + operation)
                started, finished = Event(), Event()

                def contender():
                    with Session(engine) as other:
                        started.set()
                        try:
                            if operation == "insert":
                                CommItmOutService.insert(db=other, channel="C250915-SY", user="SY", payload=payload)
                            else:
                                CommItmOutService.delete(db=other, channel="C250915-SY", user="SY", number=issued.insrlNo, sequence=1)
                            return {"kind": "unexpected_success"}
                        except pyodbc.Error as exc:
                            message = extract_business_error_message(exc)
                            return {"kind": "business_error" if message else "system_error", "sqlstate": exc.args[0],
                                    "sql_error_numbers": re.findall(r"\((\d+)\)", " ".join(str(arg) for arg in exc.args))}
                        finally:
                            other.rollback()
                            finished.set()

                with ThreadPoolExecutor(max_workers=1) as pool:
                    future = pool.submit(contender)
                    assert started.wait(5)
                    assert not finished.wait(1), "Concurrent operation did not wait for owner transaction"
                    checks.append("concurrent_" + operation + "_waits_for_owner")
                    owner.rollback()
                    outcome = future.result(timeout=20)
                    outcomes[operation] = outcome
                    assert outcome["kind"] != "unexpected_success", outcome
                    checks.append("concurrent_" + operation + "_rejects_after_rollback")
                count = owner.execute(text("SELECT COUNT(*) FROM dbo.TB_COMM_ITM_RQST WHERE CHNL_CD='C250915-SY' AND RQST_ITM_NO=:n"), {"n": number}).scalar()
                assert count == 0
                checks.append("concurrent_" + operation + "_fixture_rolled_back")
                owner.rollback()
    finally:
        engine.dispose()
    return {"status": "completed_with_sql_findings", "mode": "rollback_only", "business_commits": 0, "checks": checks, "outcomes": outcomes,
            "limitations": ["owner rolls back; successful competing commits and load are not tested", "no idempotency key: identical retries create separate issues while remaining quantity permits"]}


if __name__ == "__main__":
    data = run()
    Path("docs/comm_item_out_concurrency.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(data))
