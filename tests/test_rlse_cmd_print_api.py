from datetime import date, datetime
from decimal import Decimal
import json
import unittest
from types import SimpleNamespace

from fastapi.testclient import TestClient
import pyodbc

from app.main import app
from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.sal.trd_stmt_print_schema import RlseCmdPrintItem


class FakeDb:
    def __init__(self):
        self.rows = []
        self.calls = []
        self.error = None

    def execute(self, sql, params):
        self.calls.append((str(sql), params))
        if self.error:
            raise self.error
        return SimpleNamespace(mappings=lambda: SimpleNamespace(all=lambda: self.rows))


class RlseCmdPrintTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {'chnlCd': 'AUTH-CHANNEL'}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = '/sal/rlse/cmd/print'
        self.body = {'fmDt': '2026-01-01', 'toDt': '2026-12-31', 'coNo': 'PRS-C001'}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def get(self, **changes):
        params = {key: value for key, value in {**self.body, **changes}.items() if value is not None}
        if 'selectedRows' in params:
            params['selectedRows'] = json.dumps(params['selectedRows'])
        return self.client.get(self.url, params=params)

    def test_empty_result_and_binding(self):
        self.assertEqual(self.get().json(), {'items': []})
        sql, params = self.db.calls[0]
        self.assertIn('EXEC dbo.SP_SAL_RLSE_CMD_PRINT', sql)
        self.assertEqual(params, {'chnl_cd': 'AUTH-CHANNEL', 'fm_dt': '2026-01-01', 'to_dt': '2026-12-31', 'area_cd': None, 'co_no': 'PRS-C001', 'select_json': None})
        self.assertNotIn('PRS-C001', sql)

    def test_null_selection_and_area(self):
        self.assertEqual(self.get(selectedRows=None, areaCd=None).status_code, 200)
        self.assertIsNone(self.db.calls[-1][1]['select_json'])

    def test_specific_area(self):
        self.assertEqual(self.get(areaCd='100').status_code, 200)
        self.assertEqual(self.db.calls[-1][1]['area_cd'], '100')

    def test_one_and_many_selected_rows(self):
        for count in (1, 2):
            rows = [{'rlseCmdNo': "DO';--", 'rlseCmdSeq': i} for i in range(1, count+1)]
            self.assertEqual(self.get(selectedRows=rows).status_code, 200)
            sql, params = self.db.calls[-1]
            self.assertEqual(json.loads(params['select_json']), rows)
            self.assertNotIn("DO';--", sql)

    def test_customer_required(self):
        for value in ('', '   '):
            response = self.get(coNo=value)
            self.assertEqual(response.status_code, 422)
            self.assertIn('거래처를 선택해 주세요.', response.text)
        body = dict(self.body); del body['coNo']
        self.assertEqual(self.client.get(self.url, params=body).status_code, 422)
        self.assertFalse(self.db.calls)

    def test_dates(self):
        for changes in ({'fmDt':'bad'}, {'toDt':'2026-02-30'}, {'fmDt':'2027-01-01'}):
            self.assertEqual(self.get(**changes).status_code, 422)
        self.assertFalse(self.db.calls)
        self.assertEqual(self.get(fmDt='2026-01-01', toDt='2026-01-01').status_code, 200)

    def test_empty_and_duplicate_selection(self):
        row = {'rlseCmdNo':'DO1', 'rlseCmdSeq':1}
        for rows in ([], [row, row], [row, {**row, 'rlseCmdNo':' DO1 '}]):
            self.assertEqual(self.get(selectedRows=rows).status_code, 422)
        self.assertFalse(self.db.calls)

    def test_invalid_selected_identifiers(self):
        for row in ({'rlseCmdNo':' ' ,'rlseCmdSeq':1}, {'rlseCmdNo':'DO1'}, {'rlseCmdNo':'DO1','rlseCmdSeq':True}, {'rlseCmdNo':'DO1','rlseCmdSeq':1.5}):
            self.assertEqual(self.get(selectedRows=[row]).status_code, 422)
        self.assertFalse(self.db.calls)

    def test_query_channel_cannot_override_auth(self):
        self.assertEqual(self.get(chnlCd='OTHER').status_code, 200)
        self.assertEqual(self.db.calls[-1][1]['chnl_cd'], 'AUTH-CHANNEL')

    def test_missing_channel(self):
        for user in ({}, {'chnlCd':'   '}):
            self.user = user
            self.assertEqual(self.get().status_code, 401)
        self.assertFalse(self.db.calls)

    def test_authentication(self):
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.get().status_code, (401,403))
        self.assertFalse(self.db.calls)

    def test_all_columns_and_decimal_precision(self):
        pairs = [
            ('rn','RN'), ('alsNo','ALS_NO'), ('rlseCmdNo','RLSE_CMD_NO'), ('rlseCmdSeq','RLSE_CMD_SEQ'),
            ('slRlseNm','SL_RLSE_NM'), ('slRlseNo','SL_RLSE_NO'), ('slRlseSeq','SL_RLSE_SEQ'),
            ('slRlseDt','SL_RLSE_DT'), ('slDueDt','SL_DUE_DT'), ('knt','KNT'), ('creDt','CRE_DT'),
            ('slCoCd','SL_CO_CD'), ('coNm','CO_NM'), ('coNo','CO_NO'), ('hdqtrPstNo','HDQTR_PST_NO'),
            ('hdqtrAddr','HDQTR_ADDR'), ('hdqtrPhnNo','HDQTR_PHN_NO'), ('itmCd','ITM_CD'),
            ('itmNm','ITM_NM'), ('itmSzNm','ITM_SZ_NM'), ('uomNm','UOM_NM'), ('slItmQty','SL_ITM_QTY'),
            ('itmQty','ITM_QTY'), ('rmnQty','RMN_QTY'), ('slItmPrcVal','SL_ITM_PRC_VAL'),
            ('itmPrc','ITM_PRC'), ('slRtnItmTaxAmt','SL_RTN_ITM_TAX_AMT'), ('itmAmt','ITM_AMT'),
            ('itmRmk','ITM_RMK'), ('chnlCd','CHNL_CD'),
        ]
        self.assertEqual(len(pairs), 30)
        numeric = {'rlseCmdSeq','slRlseSeq','slItmQty','itmQty','rmnQty','slItmPrcVal','itmPrc','slRtnItmTaxAmt','itmAmt'}
        row = {col: Decimal('123456789012345.123') if name in numeric else 1 if name in ('rn','knt') else name for name,col in pairs}
        row.update(SL_RLSE_DT=date(2026,1,1), SL_DUE_DT='2026-01-02', CRE_DT=datetime(2026,1,2,13,55), ITM_RMK=None)
        self.db.rows = [row]
        response = self.get(); self.assertEqual(response.status_code, 200)
        item = response.json()['items'][0]
        for name,col in pairs:
            if name in numeric: self.assertEqual(item[name], '123456789012345.123')
            elif name not in ('slRlseDt','creDt'): self.assertEqual(item[name], row[col])
        self.assertEqual(item['slRlseDt'], '2026-01-01')
        self.assertEqual(item['creDt'], '2026-01-02 13:55:00')
        self.assertNotEqual(item['coNo'], item['slCoCd'])

    def test_null_columns(self):
        self.db.rows = [{name:None for name in ['RN','ITM_QTY','SL_RLSE_DT','CRE_DT']}]
        response = self.get()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()['items'][0]), set(RlseCmdPrintItem.model_fields))
        self.assertTrue(all(value is None for value in response.json()['items'][0].values()))

    def test_business_errors(self):
        messages = ['거래처를 선택해 주세요.', '조회 시작일자를 확인해 주세요.', '조회 종료일자를 확인해 주세요.', '출력할 출고지시 내역을 선택해 주세요.', '중복 선택된 출고지시 내역이 있습니다.', '선택한 출고지시 내역이 없거나 해당 거래처의 내역이 아닙니다.', '서로 다른 거래처는 함께 출력할 수 없습니다.']
        for message in messages:
            self.db.error = pyodbc.Error('42000', f'[SQL Server]{message} (50001) (SQLExecDirectW)')
            response = self.get(selectedRows=[{'rlseCmdNo':'MISSING', 'rlseCmdSeq':999}])
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json(), {'detail':message})

    def test_internal_error_is_hidden(self):
        self.db.error = pyodbc.Error('08001', 'server=private; password=secret')
        response = self.get()
        self.assertEqual(response.status_code, 500)
        self.assertNotIn('private', response.text)
        self.assertNotIn('secret', response.text)

    def test_get_json_validation_and_old_post(self):
        self.assertEqual(self.client.post(self.url, json=self.body).status_code, 405)
        for value in ('bad json', '{}', '[null]'):
            self.assertEqual(self.client.get(self.url, params={**self.body, 'selectedRows':value}).status_code, 422)
        self.assertFalse(self.db.calls)
        self.assertEqual(self.client.get(self.url, params={**self.body, 'selectedRows':'null'}).status_code, 200)

    def test_openapi(self):
        schema = app.openapi()
        operation = schema['paths'][self.url]['get']
        self.assertEqual(operation['tags'], ['SAL - 거래명세서 발행'])
        self.assertEqual(operation['summary'], 'Get Sales Statement Issue Data')
        self.assertTrue(operation['security'])
        self.assertNotIn('requestBody', operation)
        self.assertNotIn('post', schema['paths'][self.url])
        self.assertEqual({p['name'] for p in operation['parameters']}, {'fmDt','toDt','coNo','areaCd','selectedRows'})
        selected = next(p for p in operation['parameters'] if p['name'] == 'selectedRows')
        self.assertEqual(len(selected['examples']), 3)
        self.assertEqual(len(schema['components']['schemas']['RlseCmdPrintItem']['properties']),30)
        self.assertIn('/sal/sl/result/list', schema['paths'])
        self.assertIn('/sal/trd/stmt/list', schema['paths'])


if __name__ == '__main__':
    unittest.main()
