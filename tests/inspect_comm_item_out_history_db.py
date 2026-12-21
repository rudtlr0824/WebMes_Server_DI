"""Read-only metadata inspection for the proposed history response extension."""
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
        result = {"modules": rows("""
            SELECT SCHEMA_NAME(o.schema_id) AS schema_name, o.name, m.definition
            FROM sys.objects o JOIN sys.sql_modules m ON m.object_id=o.object_id
            WHERE o.name IN ('SP_COMM_ITM_OUT_HIST_LIST','SP_COMM_ITM_OUT_DTL_LIST',
                             'SP_CD_ITM_LIST','SP_CD_ITM_GRP_LIST','CD_SYS_CLSS_FNC','MV_TB_CD_ITM')
        """), "columns": rows("""
            SELECT OBJECT_NAME(c.object_id) AS table_name, c.name, TYPE_NAME(c.user_type_id) AS type,
                   c.max_length, c.precision, c.scale, c.is_nullable
            FROM sys.columns c WHERE c.object_id IN
              (OBJECT_ID('dbo.TB_CD_ITM'),OBJECT_ID('dbo.TB_CD_ITM_GRP'),
               OBJECT_ID('dbo.TB_SYS_CLSS_CD'),OBJECT_ID('dbo.TB_COMM_ITM_RQST'),
               OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
            ORDER BY table_name, c.column_id
        """), "unique_keys": rows("""
            SELECT OBJECT_NAME(i.object_id) AS table_name, i.name, c.name AS column_name, ic.key_ordinal
            FROM sys.indexes i JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id
            JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
            WHERE i.is_unique=1 AND i.object_id IN (OBJECT_ID('dbo.TB_CD_ITM'),OBJECT_ID('dbo.TB_CD_ITM_GRP'),
              OBJECT_ID('dbo.TB_SYS_CLSS_CD'),OBJECT_ID('dbo.TB_COMM_ITM_RQST'),OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
            ORDER BY table_name, i.name, ic.key_ordinal
        """)}
        conn.rollback()
        return result


if __name__ == "__main__":
    result = inspect()
    Path("docs/comm_item_out_history_db.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved history and item classification metadata; no DB changes")
