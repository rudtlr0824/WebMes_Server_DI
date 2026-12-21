"""Read-only final preflight and exact raw procedure backup. No procedure EXEC."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sqlalchemy import text
from app.db.session import engine


def main():
    original = json.loads((ROOT/'docs/sys_notice_db.json').read_text(encoding='utf-8'))
    with engine.connect() as db:
        output = dict(db.execute(text("SELECT DB_NAME() AS database_name, CONVERT(varchar(128), DATABASEPROPERTYEX(DB_NAME(),'Collation')) AS collation")).mappings().one())
        if output['database_name'] != 'KSTD':
            raise RuntimeError('Expected KSTD')
        output['procedures'] = [dict(r) for r in db.execute(text("""
            SELECT p.name, OBJECT_DEFINITION(p.object_id) AS definition,
                   m.uses_ansi_nulls, m.uses_quoted_identifier
            FROM sys.procedures p JOIN sys.sql_modules m ON m.object_id=p.object_id
            WHERE p.name LIKE 'SP_SYS_NTC_%' OR p.name LIKE 'SP_SYS_RQST_%'
               OR p.name IN ('SP_SYS_CD_INSERT', 'SP_SYS_USR_UPDATE') ORDER BY p.name
        """)).mappings()]
        output['columns'] = [dict(r) for r in db.execute(text("""
            SELECT name, TYPE_NAME(user_type_id) AS type_name, max_length, collation_name, is_nullable,
                   CONVERT(int, COLLATIONPROPERTY(collation_name, 'CodePage')) AS code_page
            FROM sys.columns WHERE object_id=OBJECT_ID('dbo.TB_SYS_NTC')
        """)).mappings()]
        output['triggers'] = [dict(r) for r in db.execute(text("""
            SELECT name, is_disabled, OBJECT_DEFINITION(object_id) AS definition
            FROM sys.triggers WHERE parent_id=OBJECT_ID('dbo.TB_SYS_NTC')
        """)).mappings()]
        output['roundtrips'] = []
        for value in ['한글 제목 및 내용 검증 가나다', 'A/C 공지사항 게시판', '한글😀']:
            r = dict(db.execute(text("""
                SELECT CAST(CAST(:value AS nvarchar(max)) AS varchar(200)) AS varchar_value,
                  CAST(CAST(CAST(:value AS nvarchar(max)) AS varchar(max)) AS nvarchar(max)) AS body_value,
                  DATALENGTH(CAST(CAST(:value AS nvarchar(max)) AS varchar(max))) AS byte_length
            """), {'value': value}).mappings().one())
            output['roundtrips'].append({'input': value, **r, 'equal': r['body_value']==value})
        output['collisions'] = [dict(r) for r in db.execute(text("""
            SELECT CHNL_CD, NTC_NO, COUNT(*) AS type_count
            FROM dbo.TB_SYS_NTC WHERE NTC_SEQ=1
            GROUP BY CHNL_CD, NTC_NO HAVING COUNT(*)>1
        """)).mappings()]
        output['date_counts'] = dict(db.execute(text("""
            SELECT COUNT(*) AS total_ac,
              SUM(CASE WHEN CRE_DT IS NULL THEN 1 ELSE 0 END) AS null_dates
            FROM dbo.TB_SYS_NTC WHERE CHNL_CD=:channel AND NTC_CD IN ('A','C')
        """), {'channel': 'C250915-SY'}).mappings().one())
        output['date_predicate_checks'] = []
        for code in ('A','C'):
            for fm, to in [(None,None),('2026-10-01',None),(None,'2026-10-23'),('2026-10-01','2026-10-23')]:
                params = {'channel':'C250915-SY', 'code':code, 'fm':fm, 'to':to}
                row = dict(db.execute(text("""
                    SELECT COUNT(*) AS total,
                      COUNT(CASE WHEN (:fm IS NULL OR CRE_DT >= CONVERT(date,:fm))
                                  AND (:to IS NULL OR CRE_DT < DATEADD(day,1,CONVERT(date,:to))) THEN 1 END) AS revised,
                      COUNT(CASE WHEN CRE_DT >= CONVERT(date,:fm)
                                  AND CRE_DT < DATEADD(day,1,CONVERT(date,:to)) THEN 1 END) AS original
                    FROM dbo.TB_SYS_NTC WHERE CHNL_CD=:channel AND NTC_CD=:code
                """), params).mappings().one())
                output['date_predicate_checks'].append({'ntcCd':code,'fm_dt':fm,'to_dt':to,**row})
    output['original_snapshot_unchanged'] = all(
        next(p['definition'] for p in output['procedures'] if p['name']==old['name']) == old['definition']
        for old in original['procedures'])
    rollback = (ROOT/'sql/rollback_sys_notice_board_c.sql').read_text(encoding='utf-8')
    batches = re.split(r'^GO\s*$', rollback, flags=re.M)
    output['rollback_comparison'] = {}
    for batch in batches:
        match = re.search(r'ALTER\s+PROCEDURE\s+(?:\[?dbo\]?\.)?\[?(SP_SYS_\w+)\]?', batch, re.I)
        if not match:
            continue
        name = match[1]
        actual = next(p['definition'] for p in output['procedures'] if p['name']==name)
        normalized = lambda s: s.replace('\r\n','\n').replace('\r','\n')
        # Previous file collapses duplicate blank lines but retains SQL tokens.
        clean = lambda s: re.sub(r'\n{3,}', '\n\n', normalized(s)).strip()
        expected = re.sub(r'CREATE\s+PROCEDURE','ALTER PROCEDURE',clean(actual),count=1,flags=re.I)
        output['rollback_comparison'][name] = clean(batch[match.start():]) == expected
    folder = ROOT/'sql/backups/sys_notice_before_board_c_20261023'
    folder.mkdir(parents=True, exist_ok=True)
    for proc in output['procedures']:
        raw = proc['definition']
        if not raw:
            raise RuntimeError('Missing procedure definition')
        proc['sha256'] = hashlib.sha256(raw.encode('utf-8')).hexdigest()
        path = folder/(proc['name']+'.sql')
        if path.exists() and path.read_bytes() != raw.encode('utf-8'):
            raise RuntimeError('Refusing to overwrite different backup: '+str(path))
        path.write_bytes(raw.encode('utf-8'))
    (ROOT/'docs/sys_notice_final_review_db.json').write_text(json.dumps(output,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(json.dumps({k:v for k,v in output.items() if k not in ('procedures','columns','triggers')},ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
