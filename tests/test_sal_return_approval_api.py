import unittest
from decimal import Decimal
import pyodbc
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import get_db
from app.core.dependencies import get_current_user
from test_sal_return_registration_api import FakeDb


class ApprovalApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {'chnlCd': 'C250915-SY', 'usrId': 'SY'}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.base = '/inaud/sal/return/approval'
        self.item = self.base + '/QC261021-0001/1'
        self.query = {'fmDt': '2026-10-01', 'toDt': '2026-10-21'}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_list_filters_and_empty(self):
        for status in [None, 'R', 'A', 'C', '*']:
            query = {**self.query, 'coNo': 'PRS-C001', 'areaCd': '100'}
            if status is not None:
                query['rtnSt'] = status
            r = self.client.get(self.base + '/list', params=query)
            self.assertEqual((r.status_code, r.json()), (200, []))
            self.assertEqual(self.db.calls[-1][1], {
                'chnl_cd': 'C250915-SY', 'fm_dt': '2026-10-01',
                'to_dt': '2026-10-21', 'co_no': 'PRS-C001',
                'area_cd': '100', 'rtn_st': status})

    def test_mapping_all_list_columns(self):
        from app.schemas.sal.sal_rtn_aprv_list_schema import SalRtnAprvListItem
        import re
        row = {}
        for name, field in SalRtnAprvListItem.model_fields.items():
            column = re.sub(r'(?<!^)(?=[A-Z])', '_', name).upper()
            row[column] = None
        row.update(RTN_QTY=Decimal('2.12345'), APRV_POSS_FLG='N',
                   UNDO_POSS_FLG='Y', ORG_LOT_NO='LOT-1', RTN_ST='A')
        self.db.rows = [row]
        r = self.client.get(self.base + '/list', params=self.query)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(len(r.json()[0]), 42)
        self.assertEqual(r.json()[0]['rtnQty'], '2.12345')
        self.assertEqual(r.json()[0]['orgLotNo'], 'LOT-1')

    def test_approval_body_identity_and_response(self):
        for body in [None, {}, {'inaudDt': '2026-10-21'}]:
            self.db = FakeDb()
            self.db.cur.description = [(n,) for n in ['RTN_CD', 'RTN_NO', 'RTN_SEQ', 'RTN_ST', 'INSRL_NO', 'INSRL_SEQ', 'RTN_QTY']]
            self.db.cur.rows = [('OK', 'QC261021-0001', Decimal(1), 'A', 'I261021-0002', Decimal(1), Decimal('2.00000'))]
            r = self.client.post(self.item, **({} if body is None else {'json': body}))
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()['insrlNo'], 'I261021-0002')
            self.assertEqual(r.json()['rtnQty'], '2.00000')
            self.assertEqual(self.db.cur.calls[0][1], ('C250915-SY', 'QC261021-0001', 1, 'SY', (body or {}).get('inaudDt')))
            self.assertEqual((self.db.commits, self.db.rollbacks), (1, 0))
            self.assertTrue(self.db.cur.closed)

    def test_cancel_mapping_no_body(self):
        self.db.cur.description = [(n,) for n in ['RTN_CD', 'RTN_NO', 'RTN_SEQ', 'RTN_ST', 'DEL_INSRL_NO', 'DEL_INSRL_SEQ']]
        self.db.cur.rows = [('OK', 'QC261021-0001', 1, 'R', 'I261021-0002', Decimal(1))]
        r = self.client.post(self.item + '/cancel')
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()['delInsrlSeq'], '1')
        self.assertEqual(self.db.cur.calls[0][1], ('C250915-SY', 'QC261021-0001', 1, 'SY'))

    def test_validation_no_db_access(self):
        for q in [{}, {'fmDt': 'bad', 'toDt': '2026-10-21'}, {**self.query, 'rtnSt': 'Y'}, {'fmDt': '2026-10-22', 'toDt': '2026-10-21'}]:
            self.assertEqual(self.client.get(self.base + '/list', params=q).status_code, 422)
        for body in [{'inaudDt': 'bad'}, {'inaudDt': '1700-01-01'}, {'chnlCd': 'spoof'}, {'usrId': 'spoof'}]:
            self.assertEqual(self.client.post(self.item, json=body).status_code, 422)
        for seq in ['0', '100000', '1.5']:
            self.assertEqual(self.client.post(self.base + '/QC/' + seq).status_code, 422)
        self.assertEqual(self.db.calls, [])
        self.assertEqual(self.db.cur.calls, [])

    def test_db_state_errors_and_rollback(self):
        for suffix, message, code in [('', 'Only pending returns can be approved.', 53905), ('/cancel', 'Only approved returns can be cancelled.', 54005), ('/cancel', 'Used RBS receipt cannot be cancelled.', 54013)]:
            self.db = FakeDb()
            self.db.cur.error = pyodbc.Error('42000', f'[SQL Server]{message} ({code})')
            r = self.client.post(self.item + suffix)
            self.assertEqual(r.status_code, 400, r.text)
            self.assertEqual(r.json()['detail'], message)
            self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))

    def test_deferred_and_system_error(self):
        for suffix in ['', '/cancel']:
            for deferred in [False, True]:
                self.db = FakeDb()
                setattr(self.db.cur, 'deferred_error' if deferred else 'error', pyodbc.Error('08001', 'server=private'))
                r = self.client.post(self.item + suffix)
                self.assertEqual(r.status_code, 500)
                self.assertNotIn('private', r.text)
                self.assertEqual((self.db.commits, self.db.rollbacks), (0, 1))
                self.assertTrue(self.db.cur.closed)

    def test_auth_and_openapi(self):
        self.user = {}
        self.assertEqual(self.client.post(self.item).status_code, 401)
        self.assertEqual(self.client.post(self.item + '/cancel').status_code, 401)
        self.assertEqual(self.client.get(self.base + '/list', params=self.query).status_code, 401)
        paths = app.openapi()['paths']
        self.assertNotIn('requestBody', paths[self.base + '/{rtn_no}/{rtn_seq}/cancel']['post'])
        self.assertFalse(paths[self.base + '/{rtn_no}/{rtn_seq}']['post']['requestBody'].get('required', False))
        for path in [self.base+'/list', self.base+'/{rtn_no}/{rtn_seq}', self.base+'/{rtn_no}/{rtn_seq}/cancel']:
            op = paths[path]['get' if path.endswith('/list') else 'post']
            self.assertTrue(op['security'])
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.post(self.item).status_code, (401, 403))

