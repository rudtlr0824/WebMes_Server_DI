"""Explicit catalog-only inspection. Never executes business procedures or DML."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc
from app.db.session import connection_string

PROCEDURES = [
    "SP_COMM_ITM_RQST_LIST", "SP_COMM_ITM_RQST_DTL_LIST",
    "SP_COMM_ITM_RQST_INSERT", "SP_COMM_ITM_RQST_DTL_INSERT",
    "SP_COMM_ITM_RQST_UPDATE", "SP_COMM_ITM_RQST_DTL_UPDATE",
    "SP_COMM_ITM_RQST_DTL_DELETE", "SP_COMM_ITM_RQST_DELETE",
]


def inspect():
    output = {"checked_at_utc": datetime.now(timezone.utc).isoformat()}
    try:
        with pyodbc.connect(connection_string, timeout=5, autocommit=False) as conn:
            conn.timeout = 15
            cur = conn.cursor()

            def rows(sql, *params):
                cur.execute(sql, params)
                return [dict(zip([c[0] for c in cur.description], row)) for row in cur.fetchall()]

            output["database"] = rows("SELECT DB_NAME() AS name")[0]["name"]
            if output["database"] != "KSTD":
                raise RuntimeError("Unexpected database; inspection stopped")
            output["view_definition"] = rows("SELECT HAS_PERMS_BY_NAME(DB_NAME(), 'DATABASE', 'VIEW DEFINITION') AS allowed")[0]["allowed"]
            output["requested_procedures"] = [
                {
                    "name": name,
                    "objects": rows("SELECT o.type_desc, OBJECT_DEFINITION(o.object_id) AS definition FROM sys.objects o WHERE o.object_id = OBJECT_ID(?)", "dbo." + name),
                    "parameters": rows("SELECT p.name, TYPE_NAME(p.user_type_id) AS type, p.max_length, p.precision, p.scale, p.is_output FROM sys.parameters p WHERE p.object_id = OBJECT_ID(?) ORDER BY p.parameter_id", "dbo." + name),
                }
                for name in PROCEDURES
            ]
            output["columns"] = rows("""
                SELECT OBJECT_NAME(c.object_id) AS table_name, c.name,
                       TYPE_NAME(c.user_type_id) AS type, c.max_length,
                       c.precision, c.scale, c.is_nullable, c.is_identity,
                       OBJECT_DEFINITION(c.default_object_id) AS default_definition
                FROM sys.columns c WHERE c.object_id IN
                  (OBJECT_ID('dbo.TB_COMM_ITM_RQST'), OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
                ORDER BY table_name, c.column_id
            """)
            output["keys"] = rows("""
                SELECT OBJECT_NAME(i.object_id) AS table_name, i.name, i.is_primary_key,
                       c.name AS column_name, ic.key_ordinal
                FROM sys.indexes i JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id
                JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                WHERE i.object_id IN (OBJECT_ID('dbo.TB_COMM_ITM_RQST'), OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
                ORDER BY table_name, i.name, ic.key_ordinal
            """)
            output["foreign_keys"] = rows("""
                SELECT f.name, OBJECT_NAME(f.parent_object_id) AS parent_table,
                       COL_NAME(fc.parent_object_id,fc.parent_column_id) AS parent_column,
                       OBJECT_NAME(f.referenced_object_id) AS referenced_table,
                       COL_NAME(fc.referenced_object_id,fc.referenced_column_id) AS referenced_column,
                       f.delete_referential_action_desc
                FROM sys.foreign_keys f JOIN sys.foreign_key_columns fc ON fc.constraint_object_id=f.object_id
                WHERE f.parent_object_id IN (OBJECT_ID('dbo.TB_COMM_ITM_RQST'),OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
                   OR f.referenced_object_id IN (OBJECT_ID('dbo.TB_COMM_ITM_RQST'),OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
            """)
            output["related_modules"] = rows("""
                SELECT SCHEMA_NAME(o.schema_id) AS schema_name, o.name, o.type_desc, m.definition
                FROM sys.objects o JOIN sys.sql_modules m ON m.object_id=o.object_id
                WHERE m.definition LIKE '%TB_COMM_ITM_RQST%'
                   OR m.definition LIKE '%RQST_ITM_NO%'
                   OR o.name IN ('SP_SYS_SEQ','SP_INAUD_IGF_INSERT','SP_SAL_CLT_BIL_INSERT',
                                 'SP_SYS_USR_LIST','SP_SYS_USR_DTL','SP_CD_ITM_LIST','SP_CD_ITM_CALL')
            """)
            output["checks"] = rows("""
                SELECT name, OBJECT_NAME(parent_object_id) AS table_name, definition, is_disabled
                FROM sys.check_constraints
                WHERE parent_object_id IN (OBJECT_ID('dbo.TB_COMM_ITM_RQST'),OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
            """)
            output["triggers"] = rows("""
                SELECT name, OBJECT_NAME(parent_id) AS table_name, is_disabled,
                       OBJECT_DEFINITION(object_id) AS definition
                FROM sys.triggers
                WHERE parent_id IN (OBJECT_ID('dbo.TB_COMM_ITM_RQST'),OBJECT_ID('dbo.TB_COMM_ITM_RQST_DTL'))
            """)
            output["dependencies"] = rows("""
                SELECT OBJECT_SCHEMA_NAME(referencing_id) AS schema_name,
                       OBJECT_NAME(referencing_id) AS referencing_object,
                       referenced_database_name, referenced_schema_name, referenced_entity_name
                FROM sys.sql_expression_dependencies
                WHERE referenced_entity_name IN ('TB_COMM_ITM_RQST','TB_COMM_ITM_RQST_DTL')
            """)
            conn.rollback()
        output["status"] = "inspected"
    except pyodbc.Error as exc:
        # Do not expose server, account, connection string or driver error text.
        output.update(status="connection_or_query_failed", sqlstate=exc.args[0] if exc.args else None)
    return output


if __name__ == "__main__":
    result = inspect()
    Path("docs/comm_item_request_db.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k in ("status", "database", "view_definition", "sqlstate")}, ensure_ascii=False))
