import json
import re
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
import pyodbc
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.sal.sal_rtn_status_list_schema import SalRtnStatusListItem
from test_sal_return_registration_api import FakeDb


class StatusApiTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDb()
        self.user = {'chnlCd': 'C250915-SY', 'usrId': 'SY'}
        self.previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = lambda: self.db
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app, raise_server_exceptions=False)
        self.url = '/inaud/sal/return/status/list'
        self.query = {'fmDt': '2026-10-01', 'toDt': '2026-10-31'}

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.previous)

    def test_filter_mapping_and_empty(self):
        for status in [None, 'R', 'A', 'C', '*']:
            query = {**self.query, 'areaCd': '100', 'coNo': 'PRS-C001', 'chnlCd': 'spoof', 'usrId': 'spoof'}
            if status:
                query['rtnSt'] = status
            r = self.client.get(self.url, params=query)
            self.assertEqual((r.status_code, r.json()), (200, []))
            sql, params = self.db.calls[-1]
            self.assertIn('dbo.SP_SAL_RTN_STATUS_LIST', sql)
            self.assertEqual(params, {'chnl_cd': 'C250915-SY', 'fm_dt': '2026-10-01', 'to_dt': '2026-10-31', 'co_no': 'PRS-C001', 'area_cd': '100', 'rtn_st': status})
        self.assertEqual((self.db.commits, self.db.rollbacks), (0, 0))
        self.assertEqual(self.db.cur.calls, [])

    def test_all_columns_and_precision(self):
        metadata = json.loads((Path(__file__).resolve().parents[1] / 'docs/sal_return_status_db.json').read_text(encoding='utf-8'))['metadata']
        columns = {re.sub(r'(?<!^)(?=[A-Z])', '_', n).upper(): n for n in SalRtnStatusListItem.model_fields}
        self.assertEqual(set(columns), {m['name'] for m in metadata})
        row = {}
        for m in metadata:
            t = m['system_type_name']
            row[m['name']] = (Decimal('1') if t.startswith('numeric(5') else Decimal('123.12345') if t.startswith('numeric(18,5') else Decimal('999999999999999.999') if t.startswith('numeric') else 1 if t in ['int', 'bigint'] else '2026-10-21T18:00:00' if t == 'datetime' else m['name'])
        self.db.rows = [row]
        r = self.client.get(self.url, params=self.query)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(len(r.json()[0]), 40)
        for col, field in columns.items():
            value = row[col]
            expected = str(value) if isinstance(value, Decimal) else value
            self.assertEqual(r.json()[0][field], expected, field)

    def test_validation(self):
        for query in [{}, {'fmDt': '2026-10-01'}, {'toDt': '2026-10-31'}, {**self.query, 'fmDt': 'bad'}, {**self.query, 'fmDt': '2026-11-01'}, {**self.query, 'toDt': '9999-12-31'}, {**self.query, 'rtnSt': 'Y'}, {**self.query, 'rtnSt': 'null'}, {**self.query, 'coNo': 'x'*51}, {**self.query, 'areaCd': 'x'*21}]:
            self.assertEqual(self.client.get(self.url, params=query).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_authentication(self):
        self.user = {}
        self.assertEqual(self.client.get(self.url, params=self.query).status_code, 401)
        self.assertEqual(self.db.calls, [])
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get(self.url, params=self.query).status_code, (401, 403))

    def test_common_errors(self):
        for error, status in [(pyodbc.Error('42000', '[SQL Server]Invalid return status. (54106)'), 400), (pyodbc.Error('08001', 'server=private'), 500)]:
            with patch.object(self.db, 'execute', side_effect=error):
                r = self.client.get(self.url, params=self.query)
                self.assertEqual(r.status_code, status)
                self.assertIn('detail', r.json())
                self.assertNotIn('private', r.text)

    def test_openapi_read_only(self):
        paths = app.openapi()['paths']
        self.assertEqual(set(paths[self.url]), {'get'})
        op = paths[self.url]['get']
        self.assertTrue(op['security'])
        self.assertEqual({p['name'] for p in op['parameters']}, {'fmDt', 'toDt', 'areaCd', 'coNo', 'rtnSt'})
        self.assertEqual({p['name'] for p in op['parameters'] if p['required']}, {'fmDt', 'toDt'})
        self.assertEqual(sum(len(set(ops) & {'get','post','put','delete'}) for p, ops in paths.items() if p.startswith('/inaud/sal/return')), 11)
