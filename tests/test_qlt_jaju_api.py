import base64
import json
import re
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pyodbc
from fastapi.testclient import TestClient

from app.main import app
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.qlt.qlt_jaju_work_list_schema import QltJajuWorkListItem
from app.schemas.qlt.qlt_jaju_dtl_schema import QltJajuDtlItem


class FakeDb:
    def __init__(self):
        self.rows = []
        self.calls = []
        self.commits = 0

    def execute(self, sql, params):
        self.calls.append((str(sql), params))
        return SimpleNamespace(mappings=lambda: SimpleNamespace(
            all=lambda: self.rows,
            first=lambda: self.rows[0] if self.rows else None,
        ))

    def commit(self):
        self.commits += 1


class JajuApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {'chnlCd':'C250915-SY', 'usrId':'SY'}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.work = '/qlt/jaju/work/list'
        self.detail = '/qlt/jaju-dtl'
        self.dates = {'fmDt':'2025-01-01', 'toDt':'2026-12-31'}
        self.detail_query = {'itmCd':'650-test1111', 'inspSelfClssCd':'A', 'inspSelfDt':'2026-05-28', 'inspTpCd':'S'}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_work_filter_mapping_and_empty(self):
        for filters in ({}, {'barcdVal':'test', 'routCd':'650'}, {'barcdVal':"x' OR 1=1 --", 'routCd':''}):
            response = self.client.get(self.work, params={**self.dates, **filters, 'chnlCd':'spoof', 'CHNL_CD':'spoof'})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json(), {'rtnCd':'OK', 'rtnMsg':'조회되었습니다.', 'data':[]})
            sql, params = self.db.calls[-1]
            self.assertIn('EXEC dbo.SP_QLT_JAJU_WORK_LIST', sql)
            self.assertIn('@PROD_ORD_NO = :barcd_val', sql)
            self.assertEqual(params, {'chnl_cd':'C250915-SY', 'fm_dt':'2025-01-01', 'to_dt':'2026-12-31', 'barcd_val':filters.get('barcdVal'), 'rout_cd':filters.get('routCd')})
        self.assertEqual(self.db.commits, 0)

    def test_work_all_columns_and_sql_types(self):
        snapshot = json.loads((Path(__file__).resolve().parents[1] / 'docs/qlt_jaju_db.json').read_text(encoding='utf-8'))
        mapping = {re.sub(r'(?<!^)(?=[A-Z])', '_', f).upper():f for f in QltJajuWorkListItem.model_fields}
        metadata = snapshot['SP_QLT_JAJU_WORK_LIST']['metadata']
        self.assertEqual(set(mapping), {m['name'] for m in metadata})
        row = {m['name']: (1 if m['system_type_name'] in ('int', 'bigint') else Decimal('123') if m['system_type_name'].startswith('numeric') else 123.5 if m['system_type_name']=='float' else m['name']) for m in metadata}
        self.db.rows = [row]
        response = self.client.get(self.work, params=self.dates)
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()['data'][0]
        self.assertEqual(len(result), 34)
        for col, field in mapping.items():
            self.assertEqual(result[field], str(row[col]) if isinstance(row[col], Decimal) else row[col], field)

    def test_work_preserves_sql_status_and_nulls(self):
        self.db.rows = [{'INSP_STS_NM':'미진행', 'NEXT_GBN':'A', 'NEXT_GBN_NM':'초물', 'A_KNT':0, 'MAKE_END_DT':None}]
        response = self.client.get(self.work, params=self.dates)
        self.assertEqual(response.status_code, 200)
        result = response.json()['data'][0]
        self.assertEqual((result['inspStsNm'], result['nextGbn'], result['nextGbnNm'], result['aKnt']), ('미진행', 'A', '초물', 0))
        self.assertIsNone(result['makeEndDt'])

    def test_work_validation_prevents_sql(self):
        queries = [{}, {'fmDt':'2026-01-01'}, {'toDt':'2026-12-31'}, {**self.dates, 'fmDt':'bad'}, {**self.dates, 'fmDt':'2027-01-01'}, {**self.dates, 'toDt':'9999-12-31'}, {**self.dates, 'barcdVal':'x'*51}, {**self.dates, 'routCd':'x'*51}]
        for query in queries:
            with self.subTest(query=query):
                self.assertEqual(self.client.get(self.work, params=query).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_detail_five_parameters_and_empty(self):
        for clss in ('A', 'B', 'C', 'Z'):
            for tp in ('S', 'N'):
                response = self.client.get(self.detail, params={**self.detail_query, 'inspSelfClssCd':clss, 'inspTpCd':tp, 'chnlCd':'spoof'})
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()['data'], [])
                sql, params = self.db.calls[-1]
                self.assertIn('EXEC dbo.SP_QLT_JAJU_DTL', sql)
                self.assertEqual(params, {'chnl_cd':'C250915-SY', 'itm_cd':'650-test1111', 'insp_self_clss_cd':clss, 'insp_self_dt':'2026-05-28', 'insp_tp_cd':tp})
        self.assertEqual(self.db.commits, 0)

    def test_detail_history_and_customer_identity(self):
        self.db.rows = [
            {'ITM_CD':'650-test1111', 'CUST_ITM_CD':'', 'INSP_SEQ':Decimal('1'), 'INSP_HIS_FLG':'N', 'INSP_SELF_VAL':Decimal('0.0000'), 'INSP_ITM_IMG':None, 'INSP_SELF_DT':None},
            {'ITM_CD':'650-test1111', 'CUST_ITM_CD':'test1111', 'INSP_SEQ':Decimal('1'), 'INSP_HIS_FLG':'Y', 'INSP_SELF_VAL':Decimal('0.0000'), 'INSP_SELF_VAL_5':Decimal('12345678901.1234'), 'OK_FLG':'Y', 'CFM_FLG':'Y', 'INSP_SELF_DT':'2026-05-28 00:00:00'},
        ]
        response = self.client.get(self.detail, params=self.detail_query)
        self.assertEqual(response.status_code, 200, response.text)
        first, second = response.json()['data']
        self.assertEqual((first['custItmCd'], second['custItmCd']), ('', 'test1111'))
        self.assertEqual((first['inspHisFlg'], second['inspHisFlg']), ('N', 'Y'))
        self.assertEqual((first['inspSelfVal'], second['inspSelfVal']), ('0.0000', '0.0000'))
        self.assertEqual(second['inspSelfVal5'], '12345678901.1234')
        self.assertEqual((second['okFlg'], second['cfmFlg']), ('Y', 'Y'))
        self.assertIsNone(first['inspItmImg'])
        self.assertIsNone(first['inspSelfDt'])

    def test_detail_binary_attachments(self):
        raw = b'\x89PNG\r\n\xff\x00'
        self.db.rows = [{'INSP_ITM_IMG':raw, 'ITM_PLSTE_FILE':memoryview(raw), 'ITM_STD_FILE':bytearray(raw)}]
        response = self.client.get(self.detail, params=self.detail_query)
        self.assertEqual(response.status_code, 200, response.text)
        for field in ('inspItmImg', 'itmPlsteFile', 'itmStdFile'):
            self.assertEqual(response.json()['data'][0][field], base64.b64encode(raw).decode('ascii'))

    def test_detail_all_columns(self):
        snapshot = json.loads((Path(__file__).resolve().parents[1] / 'docs/qlt_jaju_db.json').read_text(encoding='utf-8'))
        metadata = snapshot['SP_QLT_JAJU_DTL']['metadata']
        mapping = {re.sub(r'(?<!^)(?=[A-Z])', '_', f).upper():f for f in QltJajuDtlItem.model_fields}
        for prefix in ('INSP_SELF_VAL', 'OK_FLG', 'CFM_FLG'):
            for i in range(2, 6):
                mapping[f'{prefix}_{i}'] = mapping.pop(f'{prefix}{i}')
        self.assertEqual(set(mapping), {m['name'] for m in metadata})
        row = {m['name']: (Decimal('123.1200') if m['system_type_name'].startswith('numeric') and m['name']!='INSP_SEQ' else Decimal('1') if m['name']=='INSP_SEQ' else 2 if m['system_type_name']=='int' else None if m['system_type_name'].startswith('varbinary') else m['name']) for m in metadata}
        self.db.rows = [row]
        response = self.client.get(self.detail, params=self.detail_query)
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()['data'][0]
        self.assertEqual(len(result), 38)
        for col, field in mapping.items():
            self.assertEqual(result[field], str(row[col]) if isinstance(row[col], Decimal) else row[col], field)

    def test_detail_required_parameters(self):
        for field in self.detail_query:
            query = {k:v for k,v in self.detail_query.items() if k!=field}
            self.assertEqual(self.client.get(self.detail, params=query).status_code, 422)
        self.assertEqual(self.client.get(self.detail, params={**self.detail_query, 'inspSelfDt':'bad'}).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_authentication(self):
        self.user = {}
        self.assertEqual(self.client.get(self.work, params=self.dates).status_code, 401)
        self.assertEqual(self.db.calls, [])
        del app.dependency_overrides[get_current_user]
        for url, query in ((self.work, self.dates), (self.detail, self.detail_query)):
            self.assertIn(self.client.get(url, params=query).status_code, (401, 403))
        self.assertEqual(self.db.calls, [])

    def test_common_database_errors(self):
        for url, query in ((self.work, self.dates), (self.detail, self.detail_query)):
            for error, status in [(pyodbc.Error('42000', '[SQL Server]Invalid inspection class. (54302)'),400), (pyodbc.Error('08001','server=private'),500)]:
                with patch.object(self.db, 'execute', side_effect=error):
                    response = self.client.get(url, params=query)
                    self.assertEqual(response.status_code, status)
                    self.assertNotIn('private', response.text)

    def test_openapi_routes_and_security(self):
        paths = app.openapi()['paths']
        self.assertEqual(set(paths[self.work]), {'get'})
        self.assertNotIn('/inaud' + self.work, paths)
        self.assertEqual({p['name'] for p in paths[self.work]['get']['parameters']}, {'fmDt','toDt','barcdVal','routCd'})
        self.assertEqual({p['name'] for p in paths[self.work]['get']['parameters'] if p['required']}, {'fmDt','toDt'})
        self.assertIn('/qlt/jaju-his', paths)
        self.assertEqual(set(paths['/qlt/jaju']), {'post','put'})
        self.assertIn('delete', paths['/qlt/jaju-insp-del'])
        for url in (self.work, self.detail):
            self.assertTrue(paths[url]['get']['security'])

    def test_existing_write_routes_customer_identity_mock_only(self):
        cases = [
            ('POST','/qlt/jaju','SP_QLT_JAJU_INSERT',{'itmCd':'650-test1111','gbn':'A','inspDt':'2026-05-28'}),
            ('PUT','/qlt/jaju','SP_QLT_JAJU_UPDATE',{'itmCd':'650-test1111','gbn':'A','inspDt':'2026-05-28','inspSelfDt':'2026-05-28','inspSeq':'1','inspSelfVal':'1.23456','cfmFlg':'Y'}),
            ('POST','/qlt/jaju-insp-ins','SP_QLT_JAJU_INSP_INSERT',{'itmCd':'650-test1111','inspTpCd':'N'}),
            ('PUT','/qlt/jaju-insp-upd','SP_QLT_JAJU_INSP_UPDATE',{'itmCd':'650-test1111','inspTpCd':'N','inspSeq':'1'}),
            ('DELETE','/qlt/jaju-insp-del','SP_QLT_JAJU_INSP_DELETE',{'itmCd':'650-test1111','inspTpCd':'N','inspSeq':'1'}),
        ]
        self.db.rows = [{'RTN_CD':'OK','RTN_MSG':'mock','ROW_COUNT':1}]
        for method, url, procedure, payload in cases:
            for customer in ('', 'test1111'):
                with self.subTest(method=method, url=url, customer=customer):
                    response = self.client.request(method, url, json={**payload, 'custItmCd':customer})
                    self.assertEqual(response.status_code, 200, response.text)
                    sql, params = self.db.calls[-1]
                    self.assertIn('EXEC dbo.'+procedure, sql)
                    self.assertEqual(params['cust_itm_cd'], customer)
                    self.assertEqual(params['itm_cd'], '650-test1111')
                    self.assertEqual(params['chnl_cd'], 'C250915-SY')
                    if method=='PUT' and url=='/qlt/jaju':
                        self.assertEqual(params['insp_seq'], Decimal('1'))
                        self.assertEqual(params['insp_self_val'], Decimal('1.23456'))
                        self.assertEqual(params['gbn'], 'A')
                        self.assertEqual(params['insp_dt'], '2026-05-28')
                        self.assertEqual(params['insp_self_dt'], '2026-05-28')
        self.assertEqual(self.db.commits, 10)
