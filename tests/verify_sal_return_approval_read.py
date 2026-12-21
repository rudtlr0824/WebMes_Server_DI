"""Read-only KSTD verification. Run explicitly; never executes write procedures."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages')
from fastapi.testclient import TestClient
from sqlalchemy import text
from app.main import app
from app.db.session import engine
from app.core.dependencies import get_current_user


def main():
    app.dependency_overrides[get_current_user] = lambda: {'chnlCd': 'C250915-SY', 'usrId': 'SY'}
    output = {}
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            for status in [None, 'R', 'A', 'C', '*']:
                query = {'fmDt': '2026-10-01', 'toDt': '2026-10-21'}
                if status is not None:
                    query['rtnSt'] = status
                r = client.get('/inaud/sal/return/approval/list', params=query)
                output[str(status)] = {'status': r.status_code, 'body': r.json()}
                assert r.status_code == 200, r.text
                if status is None:
                    assert all(row['rtnSt'] in ['R', 'A'] for row in r.json())
                elif status != '*':
                    assert all(row['rtnSt'] == status for row in r.json())
            for label, query in [('customer', {'coNo': 'PRS-C001'}), ('empty', {'coNo': '__NO_MATCH__'}), ('date', {'fmDt': '2026-10-20', 'toDt': '2026-10-20'})]:
                r = client.get('/inaud/sal/return/approval/list', params={'fmDt': '2026-10-01', 'toDt': '2026-10-21', **query})
                output[label] = {'status': r.status_code, 'body': r.json()}
                assert r.status_code == 200, r.text
            assert output['empty']['body'] == []
        with engine.connect() as db:
            metadata = db.execute(text("SELECT name, system_type_name, is_nullable FROM sys.dm_exec_describe_first_result_set_for_object(OBJECT_ID('dbo.SP_SAL_RTN_APRV_LIST'), 0) WHERE is_hidden = 0")).mappings().all()
            output['metadata'] = [dict(row) for row in metadata]
        Path('docs/sal_return_approval_read_verification.json').write_text(json.dumps(output, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
        print({key: (value['status'], len(value['body'])) for key, value in output.items() if key != 'metadata'})
        print('metadata columns:', len(metadata))
    finally:
        app.dependency_overrides.clear()


if __name__ == '__main__':
    main()
