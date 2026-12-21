"""Explicit read-only inspection of the existing material issue procedures."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pyodbc
from app.db.session import connection_string

NAMES = ["LIST", "DTL_LIST", "INSERT", "HIST_LIST", "DELETE"]


def inspect():
    with pyodbc.connect(connection_string, timeout=5, autocommit=False) as conn:
        conn.timeout = 20
        cur = conn.cursor()

        def rows(sql, *params):
            cur.execute(sql, params)
            return [dict(zip([c[0] for c in cur.description], row)) for row in cur.fetchall()]

        assert rows("SELECT DB_NAME() AS name")[0]["name"] == "KSTD"
        result = {}
        for suffix in NAMES:
            name = "dbo.SP_COMM_ITM_OUT_" + suffix
            result[name] = {
                "definition": rows("SELECT OBJECT_DEFINITION(OBJECT_ID(?)) AS definition", name)[0]["definition"],
                "parameters": rows("SELECT name, TYPE_NAME(user_type_id) AS type, max_length, precision, scale, is_output FROM sys.parameters WHERE object_id=OBJECT_ID(?) ORDER BY parameter_id", name),
            }
        result["triggers"] = rows("SELECT name, OBJECT_NAME(parent_id) AS table_name, OBJECT_DEFINITION(object_id) AS definition FROM sys.triggers WHERE parent_id IN (OBJECT_ID('dbo.TB_INAUD_DTL'),OBJECT_ID('dbo.TB_INAUD_MAST'))")
        conn.rollback()
        return result


if __name__ == "__main__":
    data = inspect()
    Path("docs/comm_item_out_db.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved read-only KSTD procedure and trigger metadata")
