"""Explicit KSTD read verification. Never invokes a write procedure."""
import base64
import hashlib
import json
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages')

from fastapi.testclient import TestClient
from sqlalchemy import text
from app.main import app
from app.core.dependencies import get_current_user
from app.db.session import engine
from app.schemas.qlt.qlt_jaju_work_list_schema import QltJajuWorkListItem
from app.schemas.qlt.qlt_jaju_dtl_schema import QltJajuDtlItem
from inspect_qlt_jaju_db import NAMES


def columns(model):
    result = {re.sub(r'(?<!^)(?=[A-Z])', '_', field).upper(): field for field in model.model_fields}
    for prefix in ('INSP_SELF_VAL', 'OK_FLG', 'CFM_FLG'):
        for i in range(2, 6):
            field = result.pop(f'{prefix}{i}', None)
            if field:
                result[f'{prefix}_{i}'] = field
    return result


def expected(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (bytes, bytearray, memoryview)):
        return base64.b64encode(value).decode('ascii')
    return value


def compact(value):
    if isinstance(value, dict):
        return {k: compact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [compact(v) for v in value]
    if isinstance(value, str) and len(value) > 512:
        return {'omitted_long_string': True, 'length': len(value), 'sha256': hashlib.sha256(value.encode()).hexdigest()}
    return value


def main():
    snapshot = json.loads((ROOT / 'docs/qlt_jaju_db.json').read_text(encoding='utf-8'))
    output = {'verified_on': '2026-10-23', 'channel': 'C250915-SY', 'cases': {}}
    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_current_user] = lambda: {'chnlCd': 'C250915-SY', 'usrId': 'SY'}
    work_url = '/qlt/jaju/work/list'
    detail_url = '/qlt/jaju-dtl'
    base = {'fmDt': '2025-01-01', 'toDt': '2026-12-31'}
    work_cases = [('work_all', {}), ('work_650', {'routCd': '650'}), ('work_barcode', {'barcdVal': 'test'}), ('work_empty', {'barcdVal': '__NO_JAJU_MATCH__'})]
    detail_cases = [
        ('detail_500_S', '500-ITEM001', 'S', '2026-10-23', 'A'),
        ('detail_500_N', '500-ITEM001', 'N', '2026-10-23', 'A'),
        ('detail_650_S', '650-test1111', 'S', '2026-05-28', 'A'),
        ('detail_650_N', '650-test1111', 'N', '2026-10-23', 'A'),
    ]
    detail_cases += [(f'detail_650_{tp}_{clss}', '650-test1111', tp, '2026-05-28', clss) for tp in ('S', 'N') for clss in ('B', 'C', 'Z')]
    work_sql = text('EXEC dbo.SP_QLT_JAJU_WORK_LIST @CHNL_CD=:channel, @FM_DT=:fm_dt, @TO_DT=:to_dt, @PROD_ORD_NO=:barcode, @ROUT_CD=:rout')
    detail_sql = text('EXEC dbo.SP_QLT_JAJU_DTL @CHNL_CD=:channel, @ITM_CD=:item, @INSP_SELF_CLSS_CD=:clss, @INSP_SELF_DT=:dt, @INSP_TP_CD=:tp')
    try:
        with engine.connect() as db, TestClient(app, raise_server_exceptions=False) as client:
            assert db.execute(text('SELECT DB_NAME()')).scalar() == 'KSTD'
            for label, filters in work_cases:
                query = {**base, **filters}
                raw = db.execute(work_sql, {'channel': 'C250915-SY', 'fm_dt': base['fmDt'], 'to_dt': base['toDt'], 'barcode': filters.get('barcdVal'), 'rout': filters.get('routCd')}).mappings().all()
                response = client.get(work_url, params=query)
                check(output, label, query, response, raw, QltJajuWorkListItem, snapshot['SP_QLT_JAJU_WORK_LIST']['metadata'])
                if label == 'work_barcode':
                    assert all('test' in r['PROD_ORD_NO'].lower() for r in raw)
                if label == 'work_empty':
                    assert raw == []
                if label == 'work_650':
                    assert all(r['ROUT_CD'] == '650' for r in raw)
            all_rows = output['cases']['work_all']['body']['data']
            if all_rows:
                fragment = all_rows[0]['prodOrdNo'][1:-1]
                query = {**base, 'barcdVal':fragment}
                raw = db.execute(work_sql, {'channel':'C250915-SY', 'fm_dt':base['fmDt'], 'to_dt':base['toDt'], 'barcode':fragment, 'rout':None}).mappings().all()
                response = client.get(work_url, params=query)
                check(output, 'work_barcode_positive', query, response, raw, QltJajuWorkListItem, snapshot['SP_QLT_JAJU_WORK_LIST']['metadata'])
                assert raw and all(fragment.lower() in r['PROD_ORD_NO'].lower() for r in raw)
            groups = defaultdict(list)
            for row in all_rows:
                groups[(row['routItmCd'], row['custItmCd'], row['makeDt'][:10])].append(row['procLotNo'])
            output['shared_history_candidate_groups'] = [{'routItmCd':key[0], 'custItmCd':key[1], 'workDate':key[2], 'procLotNos':values} for key, values in groups.items() if len(set(values)) > 1]
            for label, item, tp, dt, clss in detail_cases:
                query = {'itmCd': item, 'inspSelfClssCd': clss, 'inspSelfDt': dt, 'inspTpCd': tp}
                raw = db.execute(detail_sql, {'channel': 'C250915-SY', 'item': item, 'clss': clss, 'dt': dt, 'tp': tp}).mappings().all()
                response = client.get(detail_url, params=query)
                check(output, label, query, response, raw, QltJajuDtlItem, snapshot['SP_QLT_JAJU_DTL']['metadata'])
            for url, query in [(work_url, base), (detail_url, {'itmCd':'500-ITEM001', 'inspSelfClssCd':'A', 'inspSelfDt':'2026-10-23', 'inspTpCd':'S'})]:
                del app.dependency_overrides[get_current_user]
                response = client.get(url, params=query)
                assert response.status_code in (401, 403)
                output['cases']['unauthenticated_' + url] = {'status': response.status_code}
                app.dependency_overrides[get_current_user] = lambda: {'chnlCd': 'C250915-SY', 'usrId': 'SY'}
            for name in NAMES:
                definition = db.execute(text('SELECT OBJECT_DEFINITION(OBJECT_ID(:name))'), {'name':'dbo.'+name}).scalar()
                assert definition == snapshot[name]['definition'], name
            output['procedures_unchanged'] = True
            output['no_drawing_500'] = db.execute(text("SELECT COUNT(*) FROM dbo.TB_FPRF_CD_INSP_ITM_MAPG WHERE CHNL_CD=:channel AND ITM_CD='500-ITEM001'"), {'channel':'C250915-SY'}).scalar() == 0
            output['inspection_item_drawing_coverage'] = [dict(row) for row in db.execute(text("""
                SELECT D.ITM_CD, D.CUST_ITM_CD, COUNT(*) AS ITEM_COUNT,
                       (SELECT COUNT(*) FROM dbo.TB_FPRF_CD_INSP_ITM_MAPG M
                        WHERE M.CHNL_CD=D.CHNL_CD AND M.ITM_CD=D.ITM_CD
                          AND M.CUST_ITM_CD=D.CUST_ITM_CD) AS DRAWING_COUNT
                FROM dbo.TB_FPRF_CD_INSP_DTL D
                WHERE D.CHNL_CD=:channel AND D.ITM_CD IN ('500-ITEM001','650-test1111')
                GROUP BY D.CHNL_CD, D.ITM_CD, D.CUST_ITM_CD
            """), {'channel':'C250915-SY'}).mappings()]
        assert output['no_drawing_500']
        flags = {r['inspHisFlg'] for label, case in output['cases'].items() if label.startswith('detail_') for r in case.get('body', {}).get('data', [])}
        assert flags == {'Y', 'N'}, flags
        output['history_flags_observed'] = sorted(flags)
        output['openapi'] = {url: app.openapi()['paths'][url]['get'] for url in (work_url, detail_url)}
        (ROOT / 'docs/qlt_jaju_read_verification.json').write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
        print({label: (case['status'], case.get('api_count')) for label, case in output['cases'].items()})
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


def check(output, label, query, response, raw, model, metadata):
    assert response.status_code == 200, (label, response.status_code, response.text[:500])
    body = response.json()
    assert body['rtnCd'] == 'OK', label
    assert len(body['data']) == len(raw), label
    mapping = columns(model)
    assert set(mapping) == {m['name'] for m in metadata}, (label, set(mapping), metadata)
    for row, result in zip(raw, body['data']):
        for col, field in mapping.items():
            assert result[field] == expected(row[col]), (label, col)
    output['cases'][label] = {'query':query, 'status':response.status_code, 'sql_count':len(raw), 'api_count':len(body['data']), 'all_columns_equal':True, 'body':compact(body)}


if __name__ == '__main__':
    main()
