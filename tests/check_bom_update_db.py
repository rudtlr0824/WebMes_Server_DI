"""Explicit opt-in KSTD integration check; all DDL and fixture DML are rolled back.
Run from repository root: python -m tests.check_bom_update_db
"""
from pathlib import Path
from uuid import uuid4
from sqlalchemy import text
from database import engine


def main():
    channel = "BOM_TEST_" + uuid4().hex[:16]
    passed = 0
    with engine.connect() as c:
        tx = c.begin()
        try:
            assert c.execute(text("SELECT DB_NAME()")).scalar() == "KSTD"
            c.exec_driver_sql(Path("sql/SP_CD_BOM_UPDATE.sql").read_text(encoding="utf-8"))
            for code, flag in [("OLD", "N"), ("NEW", "N"), ("OFF", "Y")]:
                c.execute(text("INSERT dbo.TB_CD_ITM (CHNL_CD, ITM_CD, DELT_FLG, CRE_USR_ID, CRE_DT, UPD_USR_ID, UPD_DT) VALUES (:c,:i,:f,'BOM_TEST',GETDATE(),'BOM_TEST',GETDATE())"), {"c": channel, "i": code, "f": flag})
            c.execute(text("INSERT dbo.TB_PROD_BOM (CHNL_CD,ASSY_CD,ASSY_SEQ,CMPO_CD,ROUT_CD,ROUT_ITM_CD,INP_QTY) VALUES (:c,'A',1,'OLD','R','R-A',1),(:c,'A',2,'NEW','S','S-A',1)"), {"c": channel})

            def call(new="OMITTED", old="OLD", route="R"):
                sql = """EXEC dbo.SP_CD_BOM_UPDATE
                @CHNL_CD=:c,@ASSY_CD='A',@CMPO_CD=:old,@ASSY_SEQ=1,
                @ROUT_CD=:route,@INP_QTY=2,@TOR_VAL=3,@BOM_DESC='test',
                @LOC_RMK='loc',@EQ_NO='eq',@LOSS_RT=4,@MSEQ=5,@SEQ=6,
                @UPSEQ=7,@CMPO_SEQ=8,@USE_ST_DT=NULL,@USE_END_DT=NULL,@LOGIN_USR_ID='BOM_TEST'"""
                params = {"c": channel, "old": old, "route": route}
                if new != "OMITTED":
                    sql += ",@NEW_CMPO_CD=:new"
                    params["new"] = new
                return c.execute(text(sql), params).fetchone()

            def check(ok, label):
                nonlocal passed
                assert ok, label
                passed += 1
                print("PASS", label)

            for value in ["OMITTED", None, "OLD"]:
                check(call(value).RESULT == 1, "compatibility " + str(value))
            check(call(old="MISSING").RESULT == -1, "missing original key")
            for value, route in [("", "R"), (" \t\r\n", "R"), ("MISSING", "R"), ("OFF", "R"), ("NEW", "S")]:
                try:
                    call(value, route=route)
                except Exception:
                    check(c.execute(text("SELECT COUNT(*) FROM dbo.TB_PROD_BOM WHERE CHNL_CD=:c AND CMPO_CD='OLD' AND ROUT_CD='R' AND INP_QTY=2"), {"c": channel}).scalar() == 1, "rejected atomically " + repr(value) + " route=" + route)
                else:
                    raise AssertionError("Expected validation failure")
            check(call("NEW").RESULT == 1, "valid rename allows same assembly/component with different route")
            rows = c.execute(text("SELECT CMPO_CD,INP_QTY,TOR_VAL,LOC_RMK,EQ_NO,LOSS_RT,MSEQ,SEQ,UPSEQ,CMPO_SEQ,ROUT_ITM_CD,UPD_USR_ID FROM dbo.TB_PROD_BOM WHERE CHNL_CD=:c AND ASSY_SEQ=1"), {"c": channel}).fetchall()
            check(len(rows) == 1 and tuple(rows[0]) == ("NEW",2,3,"loc","eq",4,5,6,7,8,"R-A","BOM_TEST"), "new key and all update fields")
            check(c.execute(text("SELECT COUNT(*) FROM dbo.TB_PROD_BOM WHERE CHNL_CD=:c AND CMPO_CD='OLD'"), {"c": channel}).scalar() == 0, "old key removed")
        finally:
            tx.rollback()
            print("ROLLED BACK procedure and fixtures")
    print("Passed", passed)


if __name__ == "__main__":
    main()
