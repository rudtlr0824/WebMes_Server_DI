"""Read-only preflight for the existing self-inspection write APIs."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sqlalchemy import text
from app.db.session import engine
from inspect_qlt_jaju_db import inspect


def main():
    with engine.connect() as db:
        output = inspect(db)
        output['verified_on'] = '2026-10-23'
        output['triggers'] = [dict(row) for row in db.execute(text("""
            SELECT t.name, OBJECT_SCHEMA_NAME(t.parent_id) AS parent_schema,
                   OBJECT_NAME(t.parent_id) AS parent_table, t.is_disabled,
                   OBJECT_DEFINITION(t.object_id) AS definition
            FROM sys.triggers t
            WHERE t.parent_id = OBJECT_ID('dbo.TB_FPRF_SELF_INSP')
        """)).mappings()]
        output['test_target_count'] = db.execute(text("""
            SELECT COUNT(*) FROM dbo.TB_FPRF_SELF_INSP
            WHERE CHNL_CD=:channel AND ITM_CD='500-ITEM001'
              AND INSP_SELF_DT >= '2026-10-23' AND INSP_SELF_DT < '2026-10-25'
        """), {'channel':'C250915-SY'}).scalar_one()
        output['target_items'] = [dict(row) for row in db.execute(text("""
            SELECT ITM_CD, CUST_ITM_CD, INSP_SEQ, INSP_TP_CD, INSP_N1ST_CLSS_NM
            FROM dbo.TB_FPRF_CD_INSP_DTL
            WHERE CHNL_CD=:channel AND ITM_CD='500-ITEM001'
            ORDER BY INSP_SEQ
        """), {'channel':'C250915-SY'}).mappings()]
    path = ROOT / 'docs/qlt_jaju_write_db.json'
    path.write_text(json.dumps(output, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    print('Saved current definitions, parameters, triggers and test-target preflight.')


if __name__ == '__main__':
    main()
