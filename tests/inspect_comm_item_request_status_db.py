"""Explicit read-only inspection and execution of the existing status procedure."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pyodbc
from app.db.session import connection_string


def inspect():
    with pyodbc.connect(connection_string, timeout=5, autocommit=False) as conn:
        conn.timeout = 20
        cur = conn.cursor()

        def rows(sql, *params):
            cur.execute(sql, params)
            return [dict(zip([c[0] for c in cur.description], row)) for row in cur.fetchall()]

        assert rows("SELECT DB_NAME() AS name")[0]["name"] == "KSTD"
        name = "dbo.SP_COMM_ITM_RQST_STATUS_LIST"
        definition = rows("SELECT OBJECT_DEFINITION(OBJECT_ID(?)) AS definition", name)[0]["definition"]
        result = {"definition": definition, "definition_sha256": hashlib.sha256(definition.encode()).hexdigest(),
                  "parameters": rows("SELECT name, TYPE_NAME(user_type_id) AS type, max_length FROM sys.parameters WHERE object_id=OBJECT_ID(?) ORDER BY parameter_id", name),
                  "result_metadata": rows("SELECT name, system_type_name, is_nullable FROM sys.dm_exec_describe_first_result_set_for_object(OBJECT_ID(?),0) ORDER BY column_ordinal", name)}
        # Record only summary counts, not raw user/business data.
        data = rows("EXEC dbo.SP_COMM_ITM_RQST_STATUS_LIST @CHNL_CD=?, @FM_DT=?, @TO_DT=?", "C250915-SY", None, None)
        fixture = [r for r in data if r["RQST_ITM_NO"] == "DO261028-0001"]
        result["read_summary"] = {"rows": len(data), "preserved_request_rows": len(fixture),
                                   "unissued_rows": sum(r["INSRL_NO"] is None for r in fixture)}
        conn.rollback()
        return result


if __name__ == "__main__":
    data = inspect()
    Path("docs/comm_item_request_status_db.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"parameters": data["parameters"], "result_metadata": data["result_metadata"], "read_summary": data["read_summary"]}))
