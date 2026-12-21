"""Read-only notice metadata snapshot; never executes application procedures."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sqlalchemy import text
from app.db.session import engine


def main():
    with engine.connect() as db:
        assert db.execute(text('SELECT DB_NAME()')).scalar_one() == 'KSTD'
        output = {'database': 'KSTD', 'verified_on': '2026-10-23'}
        output['procedures'] = [dict(r) for r in db.execute(text("""
            SELECT p.name, OBJECT_DEFINITION(p.object_id) AS definition
            FROM sys.procedures p WHERE p.name LIKE 'SP_SYS_NTC_%'
               OR p.name LIKE 'SP_SYS_RQST_%' ORDER BY p.name
        """)).mappings()]
        output['keys'] = [dict(r) for r in db.execute(text("""
            SELECT i.name, i.is_unique, c.name AS column_name, ic.key_ordinal
            FROM sys.indexes i JOIN sys.index_columns ic
              ON i.object_id=ic.object_id AND i.index_id=ic.index_id
            JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
            WHERE i.object_id=OBJECT_ID('dbo.TB_SYS_NTC') AND ic.key_ordinal>0
            ORDER BY i.name, ic.key_ordinal
        """)).mappings()]
        output['columns'] = [dict(r) for r in db.execute(text("""
            SELECT c.name, TYPE_NAME(c.user_type_id) AS type_name,
                   c.max_length, c.precision, c.scale, c.is_identity
            FROM sys.columns c WHERE c.object_id=OBJECT_ID('dbo.TB_SYS_NTC')
        """)).mappings()]
    (ROOT/'docs/sys_notice_db.json').write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Saved read-only KSTD notice metadata.')


if __name__ == '__main__':
    main()
