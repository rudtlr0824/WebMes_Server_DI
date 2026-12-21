"""Validate proposed SELECT only. Never executes ALTER or creates DB objects."""
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pyodbc
from app.db.session import connection_string


def preview():
    script = Path("sql/proposed_alter_sp_comm_itm_out_hist_list.sql").read_text(encoding="utf-8")
    query = script.split("-- BEGIN PREVIEW QUERY (SELECT only; used by the read-only validation runner)", 1)[1].split("-- END PREVIEW QUERY", 1)[0].strip()
    assert query.startswith(";WITH OUT_SUM AS")
    assert not any(word in query.upper().split() for word in ("ALTER", "INSERT", "UPDATE", "DELETE", "CREATE"))
    checks = []
    with pyodbc.connect(connection_string, timeout=5, autocommit=False) as conn:
        conn.timeout = 20
        cur = conn.cursor()

        def rows(sql, *params):
            cur.execute(sql, params)
            return [dict(zip([c[0] for c in cur.description], row)) for row in cur.fetchall()]

        assert rows("SELECT DB_NAME() AS name")[0]["name"] == "KSTD"
        original = rows("SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.SP_COMM_ITM_OUT_HIST_LIST')) AS definition")[0]["definition"]
        old = rows("EXEC dbo.SP_COMM_ITM_OUT_HIST_LIST @CHNL_CD=?, @RQST_ITM_NO=?", "C250915-SY", "DO261028-0001")
        live = rows("DECLARE @CHNL_CD VARCHAR(50)=?, @RQST_ITM_NO VARCHAR(50)=?;\n" + query, "C250915-SY", "DO261028-0001")
        assert [{key: row[key] for key in old[0]} for row in live] == old if old else not live
        checks.append("live_select_compiles_and_preserves_history_rows")
        added = {"RQST_DT", "ITM_GRP_NM", "RQST_ITM_QTY", "RMN_QTY", "RQST_ITM_RSN", "RQST_DEPT_ID", "RQST_USR_ID", "RQST_ITM_RMK"}
        assert added.issubset({c[0] for c in cur.description})
        checks.append("live_select_exposes_eight_new_columns")

        # Pure SELECT fixtures: two IBM issue rounds, overlapping classification
        # validity and another channel. No temporary table or business writes.
        fixtures, values = [], []

        def fixture(name, columns, records):
            parts = []
            for record in records:
                parts.append("SELECT " + ", ".join("CAST(? AS " + kind + ") AS " + col for col, kind in columns))
                values.extend(record)
            fixtures.append(name + " AS (" + " UNION ALL ".join(parts) + ")")

        audit = [("CRE_USR_ID", "varchar(20)"), ("CRE_DT", "datetime"), ("UPD_USR_ID", "varchar(20)"), ("UPD_DT", "datetime")]
        fixture("T_D", [("CHNL_CD", "varchar(50)"), ("INSRL_NO", "varchar(15)"), ("INSRL_SEQ", "numeric(5,0)"),
                         ("ORD_NO", "varchar(50)"), ("ORD_SEQ", "numeric(5,0)"), ("INAUD_CD", "varchar(3)"),
                         ("ITM_CD", "varchar(50)"), ("INAUD_QTY", "decimal(18,5)"), ("LOC_CD", "varchar(20)"),
                         ("INAUD_RMK", "varchar(500)"), ("CLZ_FLG", "varchar(1)")] + audit,
                [(channel, number, 1, "RQ", 1, "IBM", "IT", quantity, "100", "issue remark", "N", "U", "2026-10-28", "U", "2026-10-28")
                 for channel, number, quantity in [("TEST", "O1", 1), ("TEST", "O2", 5), ("OTHER", "O1", 99)]])
        fixture("T_M", [("CHNL_CD", "varchar(50)"), ("INSRL_NO", "varchar(15)"), ("INAUD_DT", "datetime"),
                         ("ORD_TP_CD", "varchar(3)"), ("IO_CD", "varchar(1)"), ("RQST_EMPE_ID", "varchar(20)"),
                         ("AREA_CD", "varchar(3)"), ("INAUD_CLZ_DT", "datetime")],
                [(c, n, "2026-10-28", "IBM", "O", "OLDUSER", "001", None) for c, n in [("TEST", "O1"), ("TEST", "O2"), ("OTHER", "O1")]])
        fixture("T_Q", [("CHNL_CD", "varchar(50)"), ("RQST_ITM_NO", "varchar(50)"), ("RQST_DT", "datetime"),
                         ("RQST_DEPT_ID", "varchar(50)"), ("RQST_USR_ID", "varchar(50)")], [("TEST", "RQ", "2026-10-29", "DEP", "REQUESTUSER")])
        fixture("T_R", [("CHNL_CD", "varchar(50)"), ("RQST_ITM_NO", "varchar(50)"), ("RQST_ITM_SEQ", "numeric(3,0)"),
                         ("RQST_ITM_QTY", "decimal(25,13)"), ("RQST_ITM_RSN", "varchar(500)"), ("RQST_ITM_RMK", "varchar(500)")],
                [("TEST", "RQ", 1, 15, "reason", "request remark")])
        fixture("T_I", [("CHNL_CD", "varchar(50)"), ("ITM_CD", "varchar(50)"), ("ITM_NM", "varchar(100)"),
                         ("ITM_SZ_NM", "varchar(100)"), ("UOM_CD", "varchar(10)"), ("ITM_GRP_CLSS_CD", "varchar(10)")],
                [("TEST", "IT", "Item", None, "005", "FG")])
        fixture("T_C", [("CHNL_CD", "varchar(50)"), ("CLSS_TP_CD", "varchar(10)"), ("CLSS_CD", "varchar(10)"),
                         ("CLSS_DESC", "varchar(100)"), ("USE_ST_DT", "datetime"), ("USE_END_DT", "datetime"), ("DELT_FLG", "varchar(1)")],
                [("TEST", "L-001", "FG", name, start, "9999-12-30", "N") for name, start in [("Old", "2000-01-01"), ("Finished", "2020-01-01")]])
        substitutions = {"dbo.TB_INAUD_DTL": "T_D", "dbo.TB_INAUD_MAST": "T_M", "dbo.TB_COMM_ITM_RQST_DTL": "T_R",
                         "dbo.TB_COMM_ITM_RQST": "T_Q", "dbo.TB_CD_ITM": "T_I", "dbo.TB_SYS_CLSS_CD": "T_C"}
        synthetic = query
        for source, replacement in substitutions.items():
            synthetic = synthetic.replace(source, replacement)
        synthetic = "DECLARE @CHNL_CD VARCHAR(50)='TEST', @RQST_ITM_NO VARCHAR(50)='RQ';\n;WITH " + ",\n".join(fixtures) + ",\n" + synthetic[len(";WITH "):]
        tested = rows(synthetic, *values)
        assert len(tested) == 2
        assert {row["INAUD_QTY"] for row in tested} == {Decimal(1), Decimal(5)}
        assert all(row["RMN_QTY"] == Decimal(9) and row["ITM_GRP_NM"] == "Finished" for row in tested)
        assert all(row["RQST_ITM_RMK"] == "request remark" and row["INAUD_RMK"] == "issue remark" for row in tested)
        assert all(row["RQST_USR_ID"] == "REQUESTUSER" and row["RQST_EMPE_ID"] == "OLDUSER" for row in tested)
        checks.extend(["two_rounds_keep_per_issue_quantity_and_same_current_remaining", "other_channel_excluded",
                       "overlapping_classification_does_not_duplicate_rows", "request_remark_and_request_user_are_separate"])
        after = rows("SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.SP_COMM_ITM_OUT_HIST_LIST')) AS definition")[0]["definition"]
        assert original == after
        checks.append("procedure_definition_unchanged")
        conn.rollback()
    return {"mode": "read_only_select_preview", "status": "passed", "live_history_rows": len(live), "checks": checks,
            "original_definition_sha256": hashlib.sha256(original.encode()).hexdigest(), "applied": False}


if __name__ == "__main__":
    result = preview()
    Path("docs/comm_item_out_history_preview.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))
