import re
import unittest
from decimal import Decimal
from unittest.mock import patch

import pyodbc
from fastapi.testclient import TestClient

from app.main import app
from app.core.dependencies import get_current_user
from app.db.session import get_db
from test_qlt_jaju_api import FakeDb


class JajuWriteApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {'chnlCd':'C250915-SY', 'usrId':'SY'}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = '/qlt/jaju'
        self.insert = {'itmCd':'500-ITEM001', 'custItmCd':'', 'gbn':'A', 'inspDt':'2026-10-23'}
        self.update = {**self.insert, 'inspSeq':'2', 'inspSelfDt':'2026-10-24'}
        self.db.rows = [{'RTN_CD':'OK', 'RTN_MSG':'저장되었습니다.', 'ROW_COUNT':2}]

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def assert_mapping(self, sql, params, expected):
        # Check every named SQL argument and every bind, independent of order.
        mapping = dict(re.findall(r'@(\w+)\s*=\s*:(\w+)', sql))
        self.assertEqual(set(mapping), set(expected))
        self.assertEqual(set(mapping.values()), set(params))
        self.assertEqual({name:params[bind] for name, bind in mapping.items()}, expected)

    def test_insert_all_parameters_classes_and_customers(self):
        for gbn in ('A','B','C','Z','ALL'):
            for customer in ('','test1111'):
                with self.subTest(gbn=gbn, customer=customer):
                    payload = {**self.insert, 'gbn':gbn, 'custItmCd':customer, 'chnlCd':'spoof', 'usrId':'spoof'}
                    response = self.client.post(self.url, json=payload)
                    self.assertEqual(response.status_code, 200, response.text)
                    self.assertEqual(response.json(), {'rtnCd':'OK','rtnMsg':'저장되었습니다.','rowCount':2})
                    sql, params = self.db.calls[-1]
                    self.assertIn('EXEC dbo.SP_QLT_JAJU_INSERT', sql)
                    self.assert_mapping(sql, params, {'CHNL_CD':'C250915-SY','ITM_CD':'500-ITEM001','CUST_ITM_CD':customer,'GBN':gbn,'INSP_DT':'2026-10-23','CRE_USR_ID':'SY','UPD_USR_ID':'SY'})
        self.assertEqual(self.db.commits, 10)

    def test_update_all_fifteen_values_classes_customers_and_dates(self):
        for gbn in ('A','B','C','Z'):
            for customer in ('','test1111'):
                with self.subTest(gbn=gbn, customer=customer):
                    payload = {**self.update, 'gbn':gbn, 'custItmCd':customer}
                    expected = {'ITM_CD':'500-ITEM001','INSP_SEQ':Decimal('2'),'GBN':gbn,'INSP_DT':'2026-10-23','INSP_SELF_DT':'2026-10-24','UPD_USR_ID':'SY','CHNL_CD':'C250915-SY','CUST_ITM_CD':customer}
                    for i in range(1, 6):
                        api_suffix = str(i) if i > 1 else ''
                        sql_suffix = '_' + str(i) if i > 1 else ''
                        value = f'{i}.12345'
                        payload['inspSelfVal'+api_suffix] = value
                        payload['okFlg'+api_suffix] = 'Y' if i % 2 else 'N'
                        payload['cfmFlg'+api_suffix] = 'N' if i % 2 else 'Y'
                        expected['INSP_SELF_VAL'+sql_suffix] = Decimal(value)
                        expected['OK_FLG'+sql_suffix] = payload['okFlg'+api_suffix]
                        expected['CFM_FLG'+sql_suffix] = payload['cfmFlg'+api_suffix]
                    self.db.rows = [{'RTN_CD':'OK','RTN_MSG':'수정되었습니다.','ROW_COUNT':1}]
                    response = self.client.put(self.url, json=payload)
                    self.assertEqual(response.status_code, 200, response.text)
                    self.assertEqual(response.json(), {'rtnCd':'OK','rtnMsg':'수정되었습니다.','rowCount':1})
                    sql, params = self.db.calls[-1]
                    self.assertIn('EXEC dbo.SP_QLT_JAJU_UPDATE', sql)
                    self.assert_mapping(sql, params, expected)
        self.assertEqual(self.db.commits, 8)

    def test_duplicate_insert_ng_response_is_preserved(self):
        message = '추가된 자주검사 데이터가 없습니다. 이미 등록되었거나 기준 항목이 없습니다.'
        self.db.rows = [{'RTN_CD':'NG','RTN_MSG':message,'ROW_COUNT':0}]
        response = self.client.post(self.url, json=self.insert)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'rtnCd':'NG','rtnMsg':message,'rowCount':0})
        self.assertEqual(self.db.commits, 1)

    def test_missing_update_target_ng_response_is_preserved(self):
        self.db.rows = [{'RTN_CD':'NG','RTN_MSG':'수정 대상 데이터가 없습니다.','ROW_COUNT':0}]
        response = self.client.put(self.url, json=self.update)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'rtnCd':'NG','rtnMsg':'수정 대상 데이터가 없습니다.','rowCount':0})
        self.assertEqual(self.db.commits, 1)

    def test_omitted_values_are_sent_as_null_not_preserved(self):
        response = self.client.put(self.url, json={**self.update, 'inspSelfVal':'1.2000'})
        self.assertEqual(response.status_code, 200)
        params = self.db.calls[-1][1]
        self.assertEqual(params['insp_self_val'], Decimal('1.2000'))
        for i in range(1, 6):
            suffix = '_' + str(i) if i > 1 else ''
            if i > 1:
                self.assertIsNone(params['insp_self_val'+suffix])
            self.assertIsNone(params['ok_flg'+suffix])
            self.assertIsNone(params['cfm_flg'+suffix])

    def test_explicit_zero_empty_and_null_values(self):
        response = self.client.put(self.url, json={**self.update, 'inspSelfVal':'0.00000','inspSelfVal2':None,'okFlg':'','cfmFlg':'N'})
        self.assertEqual(response.status_code, 200)
        params = self.db.calls[-1][1]
        self.assertEqual(params['insp_self_val'], Decimal('0.00000'))
        self.assertIsNone(params['insp_self_val_2'])
        self.assertEqual(params['ok_flg'], '')
        self.assertEqual(params['cfm_flg'], 'N')

    def test_required_fields_and_invalid_values_never_execute(self):
        for method, payload in (('POST', self.insert), ('PUT', self.update)):
            for field in payload:
                invalid = {k:v for k,v in payload.items() if k!=field}
                self.assertEqual(self.client.request(method, self.url, json=invalid).status_code, 422)
            for changes in ({'inspDt':'bad'}, {'custItmCd':None}, {'custItmCd':'x'*51}, {'itmCd':'x'*26}, {'gbn':'x'*21}):
                self.assertEqual(self.client.request(method, self.url, json={**payload, **changes}).status_code, 422)
        for changes in ({'inspSeq':'bad'}, {'inspSelfDt':'bad'}, {'inspSelfVal':'bad'}, {'cfmFlg':'YY'}, {'okFlg5':'x'*21}):
            self.assertEqual(self.client.put(self.url, json={**self.update, **changes}).status_code, 422)
        self.assertEqual(self.db.calls, [])
        self.assertEqual(self.db.commits, 0)

    def test_authentication_and_missing_channel_never_execute(self):
        self.user = {}
        for method, payload in (('POST', self.insert), ('PUT', self.update)):
            self.assertEqual(self.client.request(method, self.url, json=payload).status_code, 401)
        del app.dependency_overrides[get_current_user]
        for method, payload in (('POST', self.insert), ('PUT', self.update)):
            self.assertIn(self.client.request(method, self.url, json=payload).status_code, (401,403))
        self.assertEqual(self.db.calls, [])
        self.assertEqual(self.db.commits, 0)

    def test_login_user_aliases_and_body_cannot_override_channel(self):
        for user in ({'CHNL_CD':'C250915-SY','USR_ID':'SY'}, {'chnl_cd':'C250915-SY','usr_id':'SY'}, {'chnlCd':'C250915-SY','sub':'SY'}):
            self.user = user
            for method, payload in (('POST', self.insert), ('PUT', self.update)):
                response = self.client.request(method, self.url, json={**payload, 'chnlCd':'spoof','updUsrId':'spoof'})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(self.db.calls[-1][1]['chnl_cd'], 'C250915-SY')
                self.assertEqual(self.db.calls[-1][1]['upd_usr_id'], 'SY')

    def test_openapi_existing_contract(self):
        schema = app.openapi()
        self.assertEqual(set(schema['paths'][self.url]), {'post','put'})
        self.assertNotIn('/inaud'+self.url, schema['paths'])
        for method in ('post','put'):
            operation = schema['paths'][self.url][method]
            self.assertTrue(operation['security'])
            self.assertNotIn('chnlCd', [p['name'] for p in operation.get('parameters',[])])
        for name in ('QltJajuInsRequest','QltJajuUpdRequest'):
            self.assertNotIn('chnlCd', schema['components']['schemas'][name]['properties'])

    def test_database_exception_contract(self):
        for method, payload in (('POST', self.insert), ('PUT', self.update)):
            for error, status in ((pyodbc.Error('42000','[SQL Server]Invalid inspection. (54302)'),400), (pyodbc.Error('08001','server=private'),500)):
                with patch.object(self.db, 'execute', side_effect=error):
                    response = self.client.request(method, self.url, json=payload)
                    self.assertEqual(response.status_code, status)
                    self.assertNotIn('private', response.text)
        self.assertEqual(self.db.commits, 0)
