from decimal import Decimal
import unittest

import test_clt_status_api
from app.main import app


class MonthlyTests(unittest.TestCase):
    setUp = test_clt_status_api.CltStatusApiTests.setUp
    tearDown = test_clt_status_api.CltStatusApiTests.tearDown

    def test_monthly_filters_defaults_and_negative_decimal(self):
        url = '/sal/clt/status/co/month/list'
        self.db.rows = [{"RN": 1, "CO_NO": "PRS-C001", "CO_NM": "세림오토모텍", "PREV_RMN_AMT": Decimal('0.000'), "CUR_SALE_AMT": Decimal('100000.000'), "CUR_CLT_AMT": Decimal('7013000.000'), "CUR_DC_AMT": Decimal('1300.000'), "RMN_AMT": Decimal('-6914300.000')}]
        for filters in [{}, {'coNo': 'PRS-C001', 'areaCd': '100'}, {'coNo': '', 'areaCd': 'null'}]:
            response = self.client.get(url, params={'ym': '2026-10', **filters, 'chnlCd': 'spoof'})
            self.assertEqual(response.status_code, 200, response.text)
            item = response.json()['items'][0]
            self.assertEqual(item, {'rn': 1, 'coNo': 'PRS-C001', 'coNm': '세림오토모텍', 'prevRmnAmt': '0.000', 'curSaleAmt': '100000.000', 'curCltAmt': '7013000.000', 'curDcAmt': '1300.000', 'rmnAmt': '-6914300.000'})
            sql, bound = self.db.calls[-1]
            self.assertIn('EXEC dbo.SP_SAL_CLT_STATUS_CO_MON_LIST', sql)
            self.assertEqual(bound, {'chnl_cd': 'channel-one', 'ym': '2026-10', 'co_no': 'PRS-C001' if filters.get('coNo') else None, 'area_cd': '100' if filters.get('areaCd') == '100' else None})
        self.db.rows = []
        self.assertEqual(self.client.get(url, params=self.params).json(), {'items': []})

    def test_monthly_and_history_invalid_months_do_not_query(self):
        for url in ['/sal/clt/status/co/month/list', self.urls[2]]:
            for ym in ['202610', '2026-10-21', '2026-00', '2026-13', '0000-01', '', '2026-1', '２０２６-10', '2026-10\n']:
                with self.subTest(url=url, ym=ym):
                    self.assertEqual(self.client.get(url, params={'ym': ym}).status_code, 422)
        self.assertEqual(self.client.get('/sal/clt/status/co/month/list').status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_history_optional_month_and_new_fields(self):
        self.db.rows = [{'RN': 1, 'MST_CLT_AMT': Decimal('3000.000'), 'CLT_AMT': Decimal('1000.000'), 'CLT_BIL_CD': 'BANK', 'CLT_DC_RT': Decimal('10.000'), 'MST_CLT_DC_AMT': Decimal('300.000'), 'MST_SETTLE_AMT': Decimal('3300.000'), 'CLT_DC_AMT': Decimal('100.000'), 'SETTLE_AMT': Decimal('1100.000'), 'LOSS_FLG': 'Y'}]
        for params, expected in [({}, None), ({'ym': '2026-10'}, '2026-10')]:
            response = self.client.get(self.urls[2], params=params)
            self.assertEqual(response.status_code, 200)
            item = response.json()['items'][0]
            for key, value in {'cltBilCd': 'BANK', 'cltDcRt': '10.000', 'mstCltAmt': '3000.000', 'mstCltDcAmt': '300.000', 'mstSettleAmt': '3300.000', 'cltAmt': '1000.000', 'cltDcAmt': '100.000', 'settleAmt': '1100.000', 'lossFlg': 'Y'}.items():
                self.assertEqual(item[key], value)
            self.assertEqual(self.db.calls[-1][1]['ym'], expected)

    def test_order_monthly_all_field_mappings_and_no_calculation(self):
        from app.schemas.sal.clt_status_list_schema import CltStatusListItem
        import re
        row = {}
        for i, (key, field) in enumerate(CltStatusListItem.model_fields.items()):
            sql = re.sub(r'(?<!^)(?=[A-Z])', '_', key).upper()
            row[sql] = Decimal(f'{i}.123') if 'Decimal' in str(field.annotation) else (i if key in ('rn', 'cltCnt') else f'value-{i}')
        self.db.rows = [row]
        response = self.client.get(self.urls[0], params=self.params)
        self.assertEqual(response.status_code, 200, response.text)
        item = response.json()['items'][0]
        self.assertEqual(len(item), 27)
        for key, value in item.items():
            source = row[re.sub(r'(?<!^)(?=[A-Z])', '_', key).upper()]
            self.assertEqual(value, str(source) if isinstance(source, Decimal) else source)
        self.assertNotIn('@FM_DT', self.db.calls[-1][0])
        self.assertNotIn('@TO_DT', self.db.calls[-1][0])

    def test_monthly_auth_errors_and_swagger_contracts(self):
        import pyodbc
        url = '/sal/clt/status/co/month/list'
        self.user = {}
        self.assertEqual(self.client.get(url, params=self.params).status_code, 401)
        self.user = {'chnlCd': 'channel-one'}
        self.db.error = pyodbc.Error('08001', 'server=private')
        response = self.client.get(url, params=self.params)
        self.assertEqual(response.status_code, 500)
        self.assertNotIn('private', response.text)
        schema = app.openapi()
        for path, expected in [(url, ['ym', 'coNo', 'areaCd']), (self.urls[0], ['ym', 'coNo', 'areaCd', 'cltSt', 'slUsrId']), ('/sal/clt/status/history/{slRlseNo}', ['slRlseNo', 'ym']), (self.urls[1], ['ym', 'coNo', 'areaCd'])]:
            operation = schema['paths'][path]['get']
            self.assertEqual([p['name'] for p in operation['parameters']], expected)
            self.assertTrue(operation['security'])
            self.assertEqual(operation['tags'], ['SAL - 수금현황'])
        for name in ['CltStatusCoMonListResponse', 'CltStatusListResponse', 'CltStatusHistResponse']:
            model = schema['components']['schemas'][name]
            self.assertTrue(model['example']['items'])
