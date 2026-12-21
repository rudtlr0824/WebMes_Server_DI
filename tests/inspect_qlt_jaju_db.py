"""Explicit metadata-only inspection of the existing KSTD procedures."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import text
from app.db.session import engine

NAMES = [
    'SP_QLT_JAJU_WORK_LIST', 'SP_QLT_JAJU_DTL', 'SP_QLT_JAJU_HIS',
    'SP_QLT_JAJU_INSERT', 'SP_QLT_JAJU_UPDATE', 'SP_QLT_JAJU_INSP_DELETE',
]


def inspect(db):
    assert db.execute(text('SELECT DB_NAME()')).scalar() == 'KSTD'
    output = {}
    for name in NAMES:
        params = {'name': 'dbo.' + name}
        output[name] = {
            'definition': db.execute(text('SELECT OBJECT_DEFINITION(OBJECT_ID(:name))'), params).scalar(),
            'parameters': [dict(r) for r in db.execute(text('SELECT p.name, TYPE_NAME(p.user_type_id) AS type, p.max_length FROM sys.parameters p WHERE p.object_id = OBJECT_ID(:name) ORDER BY parameter_id'), params).mappings()],
        }
        if name in NAMES[:2]:
            output[name]['metadata'] = [dict(r) for r in db.execute(text('SELECT name, system_type_name, is_nullable FROM sys.dm_exec_describe_first_result_set_for_object(OBJECT_ID(:name), 0) ORDER BY column_ordinal'), params).mappings()]
    output['self_insp_columns'] = [dict(r) for r in db.execute(text("SELECT c.name, TYPE_NAME(c.user_type_id) AS type FROM sys.columns c WHERE object_id = OBJECT_ID('dbo.TB_FPRF_SELF_INSP') ORDER BY column_id")).mappings()]
    return output


if __name__ == '__main__':
    with engine.connect() as db:
        output = inspect(db)
    Path('docs/qlt_jaju_db.json').write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Saved procedure definitions, parameters and result metadata to docs/qlt_jaju_db.json')
