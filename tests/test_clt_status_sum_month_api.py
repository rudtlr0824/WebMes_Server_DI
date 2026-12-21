from decimal import Decimal
import unittest

import test_clt_status_api
from app.main import app
from app.schemas.sal.clt_status_sum_schema import CltStatusSumResponse


class SummaryMonthTests(unittest.TestCase):
    setUp = test_clt_status_api.CltStatusApiTests.setUp
    tearDown = test_clt_status_api.CltStatusApiTests.tearDown

    def test_customer_and_all_examples_exact_passthrough(self):
        for filters, prev, balance, count in [({'coNo': 'PRS-C001', 'areaCd': '100'}, '0.000', '-6914300.000', 1), ({}, '2880.000', '-6911420.000', 2)]:
            self.db.rows = [{'TOTAL_PREV_RMN_AMT': Decimal(prev), 'TOTAL_SALE_AMT': Decimal('100000.000'), 'TOTAL_CLT_AMT': Decimal('7013000.000'), 'TOTAL_DC_AMT': Decimal('1300.000'), 'TOTAL_RMN_AMT': Decimal(balance), 'CO_CNT': count}]
            response = self.client.get(self.urls[1], params={'ym': '2026-10', **filters})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json(), {'totalPrevRmnAmt': prev, 'totalSaleAmt': '100000.000', 'totalCltAmt': '7013000.000', 'totalDcAmt': '1300.000', 'totalRmnAmt': balance, 'coCnt': count})
            sql, params = self.db.calls[-1]
            self.assertIn('EXEC dbo.SP_SAL_CLT_STATUS_SUM', sql)
            self.assertEqual(params, {'chnl_cd': 'channel-one', 'ym': '2026-10', 'co_no': filters.get('coNo'), 'area_cd': filters.get('areaCd')})

    def test_zero_row_precision_and_no_recalculation(self):
        for value in [Decimal('0.000'), Decimal('123456789012345.1234')]:
            self.db.rows = [{column: value for column in ['TOTAL_PREV_RMN_AMT', 'TOTAL_SALE_AMT', 'TOTAL_CLT_AMT', 'TOTAL_DC_AMT', 'TOTAL_RMN_AMT']} | {'CO_CNT': 0}]
            response = self.client.get(self.urls[1], params=self.params)
            self.assertEqual(response.status_code, 200)
            for key, actual in response.json().items():
                self.assertEqual(actual, 0 if key == 'coCnt' else str(value))

    def test_invalid_month_and_filter_lengths_never_query(self):
        for ym in ['', '202610', '2026-10-21', '2026-13', '2026-00', '0000-10', '2026-1', ' 2026-10', '２０２６-10', '2026-10\n']:
            with self.subTest(ym=ym):
                self.assertEqual(self.client.get(self.urls[1], params={'ym': ym}).status_code, 422)
        for params in [{}, {'fmDt': '2026-01-01', 'toDt': '2026-12-31'}, {'ym': '2026-10', 'coNo': 'x'*21}, {'ym': '2026-10', 'areaCd': 'x'*21}]:
            self.assertEqual(self.client.get(self.urls[1], params=params).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_normalization_removed_parameters_and_bound_injection(self):
        self.db.rows = [{'CO_CNT': 0}]
        for co, area, expected_co, expected_area in [(' PRS-C001 ', ' 100 ', 'PRS-C001', '100'), ('null', ' ', None, None), ('undefined', 'none', None, None), ("x';--", '', "x';--", None)]:
            response = self.client.get(self.urls[1], params={'ym': '2026-10', 'coNo': co, 'areaCd': area, 'chnlCd': 'spoof', 'fmDt': 'invalid', 'toDt': 'invalid', 'cltSt': 'X', 'slUsrId': 'spoof'})
            self.assertEqual(response.status_code, 200)
            sql, params = self.db.calls[-1]
            self.assertEqual(params, {'chnl_cd': 'channel-one', 'ym': '2026-10', 'co_no': expected_co, 'area_cd': expected_area})
            for removed in ['@FM_DT', '@TO_DT', '@CLT_ST', '@SL_USR_ID', "x';--"]:
                self.assertNotIn(removed, sql)

    def test_openapi_examples_fields_and_unique_existing_route(self):
        schema = app.openapi()
        operation = schema['paths'][self.urls[1]]['get']
        self.assertEqual([p['name'] for p in operation['parameters']], ['ym', 'coNo', 'areaCd'])
        self.assertTrue(operation['parameters'][0]['required'])
        self.assertTrue(operation['security'])
        self.assertIn('422', operation['responses'])
        self.assertEqual(operation['summary'], 'Get Collection Status Summary')
        self.assertEqual(sum(r.path == self.urls[1] and 'GET' in getattr(r, 'methods', set()) for r in app.routes), 1)
        self.assertEqual(set(CltStatusSumResponse.model_fields), {'totalPrevRmnAmt', 'totalSaleAmt', 'totalCltAmt', 'totalDcAmt', 'totalRmnAmt', 'coCnt'})
        examples = operation['responses']['200']['content']['application/json']['examples']
        self.assertEqual(set(examples), {'customer', 'all'})
        for example in examples.values():
            value = example['value']
            self.assertEqual(CltStatusSumResponse.model_validate(value).model_dump(mode='json'), value)


if __name__ == '__main__':
    unittest.main()
