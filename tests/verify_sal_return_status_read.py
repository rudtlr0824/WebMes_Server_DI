"""Explicit read-only KSTD API verification; no write procedures are called."""
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages')
from fastapi.testclient import TestClient
from sqlalchemy import text
from app.main import app
from app.db.session import engine
from app.core.dependencies import get_current_user
from app.schemas.sal.sal_rtn_status_list_schema import SalRtnStatusListItem


def main():
    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_current_user] = lambda: {'chnlCd': 'C250915-SY', 'usrId': 'SY'}
    output = {'channel': 'C250915-SY', 'verified_on': '2026-10-21', 'cases': {}}
    base = {'fmDt': '2026-10-01', 'toDt': '2026-10-31'}
    cases = [('all', {}, 200), ('R', {'rtnSt': 'R'}, 200), ('A', {'rtnSt': 'A'}, 200), ('C', {'rtnSt': 'C'}, 200), ('star', {'rtnSt': '*'}, 200), ('customer', {'coNo': 'PRS-C001'}, 200), ('area', {'areaCd': '100'}, 200), ('empty_customer', {'coNo': '__NO_MATCH__'}, 200), ('empty_area', {'areaCd': '__NO_MATCH__'}, 200), ('date', {'fmDt': '2026-10-20', 'toDt': '2026-10-20'}, 200), ('invalid_status', {'rtnSt': 'Y'}, 422), ('invalid_range', {'fmDt': '2026-11-01'}, 422)]
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            for label, filters, expected_status in cases:
                r = client.get('/inaud/sal/return/status/list', params={**base, **filters})
                assert r.status_code == expected_status, r.text
                rows = r.json()
                output['cases'][label] = {'query': {**base, **filters}, 'status': r.status_code, 'body': rows}
                if label in ['R', 'A', 'C']:
                    assert all(row['rtnSt'] == label for row in rows)
                if label in ['empty_customer', 'empty_area', 'date']:
                    assert rows == []
                if label == 'customer':
                    assert all(row['coNo'] == 'PRS-C001' for row in rows)
                if label == 'area':
                    assert all(row['areaCd'] == '100' for row in rows)
            assert output['cases']['all']['body'] == output['cases']['star']['body']
            for row in output['cases']['all']['body']:
                assert len(row) == 40
            del app.dependency_overrides[get_current_user]
            r = client.get('/inaud/sal/return/status/list', params=base)
            assert r.status_code in (401, 403)
            output['cases']['unauthenticated'] = {'status': r.status_code, 'body': r.json()}
        snapshot = json.loads(Path('docs/sal_return_status_db.json').read_text(encoding='utf-8'))
        with engine.connect() as db:
            definition = db.execute(text("SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.SP_SAL_RTN_STATUS_LIST'))")).scalar()
            assert definition == snapshot['definition']
        output['procedure_unchanged'] = True
        columns = {re.sub(r'(?<!^)(?=[A-Z])', '_', n).upper() for n in SalRtnStatusListItem.model_fields}
        assert columns == {m['name'] for m in snapshot['metadata']}
        output['mapped_columns'] = len(columns)
        Path('docs/sal_return_status_read_verification.json').write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
        print({label: (case['status'], len(case['body']) if isinstance(case['body'], list) else 'error') for label, case in output['cases'].items()})
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


if __name__ == '__main__':
    main()
