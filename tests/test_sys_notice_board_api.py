import base64
import hashlib
import json
import unittest
from pathlib import Path
from types import SimpleNamespace as Row

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.routers.sys import (notice_router, notice_ins_router, notice_upd_router,
                             notice_del_router, notice_dtl_router, rqst_router,
                             rqst_ins_router, rqst_upd_router, rqst_dtl_router)
from app.services.sys.notice_dtl_service import NoticeDtlService


class Result:
    def __init__(self, rows):
        self.rows = rows

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return self.rows


class FakeDb:
    def __init__(self, *results):
        self.results = list(results)
        self.calls = []
        self.commits = 0
        self.rollbacks = 0

    def execute(self, sql, params):
        self.calls.append((str(sql), params))
        if not self.results:
            raise AssertionError('Unexpected SQL call')
        return Result(self.results.pop(0))

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


class NoticeBoardApiTests(unittest.TestCase):
    def setUp(self):
        self.app = FastAPI()
        for module in (notice_router, notice_ins_router, notice_upd_router,
                       notice_del_router, notice_dtl_router, rqst_router,
                       rqst_ins_router, rqst_upd_router, rqst_dtl_router):
            self.app.include_router(module.router)
        self.db = FakeDb()
        self.app.dependency_overrides[get_db] = lambda: self.db
        self.app.dependency_overrides[get_current_user] = lambda: {
            'chnlCd': 'C250915-SY', 'usrId': 'tester'}
        self.client = TestClient(self.app)
        self.addCleanup(self.client.close)

    def test_list_default_explicit_and_legacy_parameter_mapping(self):
        for query, expected in [('', 'A'), ('?ntcCd=A', 'A'),
                                ('?ntcCd=C', 'C'), ('?ntc_cd=C', 'C')]:
            with self.subTest(query=query):
                self.db = FakeDb([Row(RN=1, NTC_NO=3, TIT_DESC='title', CRE_DT='2026-10-23')])
                response = self.client.get('/sys/notice'+query)
                self.assertEqual(response.status_code, 200)
                sql, params = self.db.calls[0]
                self.assertIn('@NTC_CD  = :ntc_cd', sql)
                self.assertEqual(params, {'chnl_cd': 'C250915-SY', 'ntc_cd': expected,
                                          'fm_dt': None, 'to_dt': None})
                self.assertEqual(response.json()['data'][0]['ntcNo'], 3)

    def test_list_dates_preserved(self):
        self.db = FakeDb([])
        response = self.client.get('/sys/notice?ntcCd=C&fm_dt=2026-10-01&to_dt=2026-10-23')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(str(self.db.calls[0][1]['fm_dt']), '2026-10-01')
        self.assertEqual(str(self.db.calls[0][1]['to_dt']), '2026-10-23')

    def test_open_date_boundaries_and_inverted_dates(self):
        for query, fm, to in [('fm_dt=2026-10-01','2026-10-01',None),
                              ('to_dt=2026-10-23',None,'2026-10-23')]:
            self.db = FakeDb([])
            self.assertEqual(self.client.get('/sys/notice?'+query).status_code, 200)
            params = self.db.calls[0][1]
            self.assertEqual(str(params['fm_dt']) if params['fm_dt'] else None, fm)
            self.assertEqual(str(params['to_dt']) if params['to_dt'] else None, to)
        self.db = FakeDb()
        self.assertEqual(self.client.get('/sys/notice?fm_dt=2026-10-23&to_dt=2026-10-01').status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_invalid_types_and_conflicting_aliases_rejected(self):
        for query in ['ntcCd=B', 'ntcCd=X', 'ntcCd=', 'ntc_cd=B',
                      'ntcCd=A&ntc_cd=C', 'ntcCd=C&ntc_cd=A']:
            with self.subTest(query=query):
                self.assertEqual(self.client.get('/sys/notice?'+query).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_insert_default_a_and_c_all_parameters_and_binary(self):
        for code in [None, 'A', 'C']:
            with self.subTest(code=code):
                self.db = FakeDb([Row(NTC_NO=17)])
                body = {'titDesc': 'title', 'subjDesc': 'body', 'file_Nm': 'a.txt',
                        'ntc_File': base64.b64encode(b'content').decode(),
                        'chnlCd': 'attacker', 'usrId': 'attacker'}
                if code:
                    body['ntcCd'] = code
                response = self.client.post('/sys/notice', json=body)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()['data']['ntcNo'], 17)
                sql, params = self.db.calls[0]
                self.assertIn('@NTC_CD       = :ntc_cd', sql)
                self.assertEqual(params, dict(chnl_cd='C250915-SY', ntc_cd=code or 'A',
                    tit_desc='title', subj_desc='body', file_nm='a.txt',
                    ntc_file=b'content', login_usr_id='tester'))
                self.assertEqual(self.db.commits, 1)

    def test_insert_invalid_type_and_null(self):
        for code in ['B', '', 'AC', 'a', None]:
            self.assertEqual(self.client.post('/sys/notice', json={
                'ntcCd': code, 'titDesc': 'title', 'subjDesc': 'body'}).status_code, 422)
        self.assertEqual(self.db.calls, [])

    def test_update_preserves_actual_type_and_passes_exact_key(self):
        for code in ['A', 'C']:
            self.db = FakeDb([Row(NTC_CD=code)], [Row(AFFECTED_ROWS=1)])
            response = self.client.put('/sys/notice/17', json={'titDesc': 'new', 'subjDesc': 'body'})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['rtnCd'], 'OK')
            self.assertEqual(self.db.calls[1][1], dict(chnl_cd='C250915-SY', ntc_no=17,
                ntc_cd=code, tit_desc='new', subj_desc='body', upd_usr_id='tester'))

    def test_update_mismatched_or_b_type_cannot_write(self):
        for actual, supplied in [('A', 'C'), ('C', 'A'), ('B', None)]:
            self.db = FakeDb([Row(NTC_CD=actual)])
            body = {'titDesc': 'new', 'subjDesc': 'body'}
            if supplied:
                body['ntcCd'] = supplied
            self.assertEqual(self.client.put('/sys/notice/17', json=body).status_code, 404)
            self.assertEqual(len(self.db.calls), 1)
            self.assertEqual(self.db.commits, 0)

    def test_delete_a_and_c(self):
        for code in ['A', 'C']:
            self.db = FakeDb([Row(NTC_CD=code)], [Row(AFFECTED_ROWS=1)])
            response = self.client.delete('/sys/notice/17?ntcCd='+code)
            self.assertEqual(response.json()['rtnCd'], 'OK')
            self.assertEqual(self.db.calls[1][1], dict(chnl_cd='C250915-SY', ntc_no=17, ntc_cd=code))

    def test_zero_affected_is_not_success(self):
        for method in ['put', 'delete']:
            self.db = FakeDb([Row(NTC_CD='C')], [Row(AFFECTED_ROWS=0)])
            response = (self.client.put('/sys/notice/17', json={'titDesc': 't', 'subjDesc': 'b'})
                        if method == 'put' else self.client.delete('/sys/notice/17'))
            self.assertEqual(response.json()['rtnCd'], 'NO_DATA')

    def test_detail_a_and_c_attachment_url(self):
        for code in ['A', 'C']:
            self.db = FakeDb([Row(NTC_CD=code)], [Row(CRE_USR_NM='tester', CRE_DT='2026-10-23',
                UPD_DT=None, SUBJ_DESC='body', HAS_FILE=1, FILE_NM='a.txt')])
            response = self.client.get('/sys/notice/17')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['data']['downloadUrl'], '/sys/notice/17/download?ntcCd='+code)
            self.assertEqual(self.db.calls[1][1]['ntc_cd'], code)

    def test_files_a_and_c_upload_replace_delete_download(self):
        for code in ['A', 'C']:
            for content in [b'first', b'replacement']:
                self.db = FakeDb([Row(NTC_CD=code)], [Row(AFFECTED_ROWS=1)])
                response = self.client.post('/sys/notice/17/file', files={'file': ('a.txt', content)})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(self.db.calls[1][1], dict(chnl_cd='C250915-SY', ntc_no=17,
                    ntc_cd=code, ntc_seq=1, file_nm='a.txt', ntc_file=content, upd_usr_id='tester'))
            self.db = FakeDb([Row(NTC_CD=code)], [Row(FILE_NM='a.txt', NTC_FILE=b'replacement')])
            response = self.client.get('/sys/notice/17/download')
            self.assertEqual(response.content, b'replacement')
            self.assertEqual(self.db.calls[1][1]['ntc_cd'], code)
            self.db = FakeDb([Row(NTC_CD=code)], [Row(AFFECTED_ROWS=1)])
            self.assertEqual(self.client.delete('/sys/notice/17/file').status_code, 200)
            self.assertEqual(self.db.calls[1][1]['ntc_cd'], code)

    def test_all_number_endpoints_reject_other_channel_and_b(self):
        for rows in [[], [Row(NTC_CD='B')]]:
            for method, suffix in [('get', ''), ('put', ''), ('delete', ''),
                                   ('post', '/file'), ('delete', '/file'), ('get', '/download')]:
                self.db = FakeDb(rows)
                kwargs = {}
                if method == 'put':
                    kwargs['json'] = {'titDesc': 't', 'subjDesc': 'b'}
                if method == 'post':
                    kwargs['files'] = {'file': ('a.txt', b'content')}
                response = self.client.request(method, '/sys/notice/17'+suffix, **kwargs)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(len(self.db.calls), 1)
                self.assertEqual(self.db.commits, 0)

    def test_collision_requires_type_and_exact_type_is_passed(self):
        self.db = FakeDb([Row(NTC_CD='A'), Row(NTC_CD='C')])
        self.assertEqual(self.client.delete('/sys/notice/17').status_code, 409)
        self.db = FakeDb([Row(NTC_CD='A'), Row(NTC_CD='C')], [Row(AFFECTED_ROWS=1)])
        self.assertEqual(self.client.delete('/sys/notice/17?ntcCd=C').status_code, 200)
        self.assertEqual(self.db.calls[1][1]['ntc_cd'], 'C')

    def test_all_number_endpoints_collision_and_explicit_type(self):
        for method, suffix in [('get',''),('put',''),('delete',''),
                               ('post','/file'),('delete','/file'),('get','/download')]:
            for explicit in [False, True]:
                with self.subTest(method=method, suffix=suffix, explicit=explicit):
                    detail = Row(CRE_USR_NM='u', CRE_DT='2026-10-23', UPD_DT=None,
                                 SUBJ_DESC='body', HAS_FILE=0, FILE_NM=None)
                    result = ([detail] if method=='get' and not suffix else
                              [Row(FILE_NM='a',NTC_FILE=b'x')] if suffix=='/download' else
                              [Row(AFFECTED_ROWS=1)])
                    self.db = FakeDb([Row(NTC_CD='A'),Row(NTC_CD='B'),Row(NTC_CD='C')], result)
                    kwargs = {}
                    if method=='put':
                        kwargs['json'] = {'titDesc':'title','subjDesc':'body'}
                        if explicit:
                            kwargs['json']['ntcCd'] = 'C'
                    if method=='post':
                        kwargs['files'] = {'file':('a', b'x')}
                    query = '?ntcCd=C' if explicit and method!='put' else ''
                    r = self.client.request(method, '/sys/notice/17'+suffix+query, **kwargs)
                    self.assertEqual(r.status_code, 200 if explicit else 409)
                    self.assertEqual(len(self.db.calls), 2 if explicit else 1)
                    if explicit:
                        self.assertEqual(self.db.calls[1][1]['ntc_cd'], 'C')

    def test_missing_attachment_is_404(self):
        self.db = FakeDb([Row(NTC_CD='C')], [])
        self.assertEqual(self.client.get('/sys/notice/17/download').status_code, 404)

    def test_auth_required(self):
        del self.app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get('/sys/notice').status_code, [401, 403])
        self.assertEqual(self.db.calls, [])

    def test_request_b_list_insert_and_attachment_contract_unchanged(self):
        self.db = FakeDb([])
        self.assertEqual(self.client.get('/sys/request').status_code, 200)
        self.assertIn("@NTC_CD  = 'B'", self.db.calls[0][0])
        self.db = FakeDb([Row(NTC_NO=8)])
        self.assertEqual(self.client.post('/sys/request', json={
            'titDesc': 'request', 'subjDesc': 'body'}).status_code, 200)
        self.assertIn('SP_SYS_RQST_INSERT', self.db.calls[0][0])
        self.db = FakeDb([Row(AFFECTED_ROWS=1)])
        self.assertEqual(self.client.post('/sys/request/8/file', files={'file': ('a', b'x')}).status_code, 200)
        self.assertEqual(self.db.calls[0][1]['ntc_cd'], 'B')

    def test_swagger_paths_defaults_enums_and_optional_update(self):
        schema = self.app.openapi()
        paths = schema['paths']
        self.assertNotIn('/sys/board', paths)
        param = next(p for p in paths['/sys/notice']['get']['parameters'] if p['name'] == 'ntcCd')
        self.assertEqual(param['schema']['default'], 'A')
        self.assertEqual(param['schema']['enum'], ['A', 'C'])
        insert = schema['components']['schemas']['NoticeInsertRequest']
        self.assertEqual(insert['properties']['ntcCd']['default'], 'A')
        self.assertNotIn('ntcCd', schema['components']['schemas']['NoticeUpdateRequest']['required'])


class NoticeSqlContractTests(unittest.TestCase):
    def test_raw_backup_hashes_and_restoration_match_review(self):
        root = Path(__file__).resolve().parents[1]
        review = json.loads((root/'docs/sys_notice_final_review_db.json').read_text(encoding='utf-8'))
        self.assertTrue(review['original_snapshot_unchanged'])
        self.assertEqual(len(review['rollback_comparison']), 8)
        self.assertTrue(all(review['rollback_comparison'].values()))
        for proc in review['procedures']:
            raw = (root/'sql/backups/sys_notice_before_board_c_20261023'/(proc['name']+'.sql')).read_bytes()
            self.assertEqual(raw.decode('utf-8'), proc['definition'])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), proc['sha256'])

    def test_real_select_enforces_channel_sequence_and_ambiguity(self):
        engine = create_engine('sqlite://')
        with Session(engine) as db:
            db.execute(text("ATTACH DATABASE ':memory:' AS dbo"))
            db.execute(text('CREATE TABLE dbo.TB_SYS_NTC (CHNL_CD TEXT, NTC_NO INT, NTC_SEQ INT, NTC_CD TEXT)'))
            db.execute(text("INSERT INTO dbo.TB_SYS_NTC VALUES ('other',17,1,'A'), ('ours',17,2,'A'), ('ours',17,1,'C')"))
            self.assertEqual(NoticeDtlService.resolve_notice_type(db=db, chnl_cd='ours', ntc_no=17), 'C')
            with self.assertRaises(HTTPException):
                NoticeDtlService.resolve_notice_type(db=db, chnl_cd='missing', ntc_no=17)
            db.execute(text("INSERT INTO dbo.TB_SYS_NTC VALUES ('ours',17,1,'A')"))
            with self.assertRaises(HTTPException) as raised:
                NoticeDtlService.resolve_notice_type(db=db, chnl_cd='ours', ntc_no=17)
            self.assertEqual(raised.exception.status_code, 409)
        engine.dispose()

    def test_migration_has_exact_keys_preserves_type_and_b_files(self):
        sql = (Path(__file__).resolve().parents[1]/'sql/alter_sys_notice_board_c.sql').read_text(encoding='utf-8')
        batches = [b for b in sql.split('\nGO\n') if 'ALTER PROCEDURE' in b]
        self.assertEqual(len(batches), 8)
        for batch in batches:
            if 'SP_SYS_NTC_LIST' in batch:
                self.assertIn('@FM_DT IS NULL OR', batch)
                self.assertIn('@TO_DT IS NULL OR', batch)
                self.assertIn('ORDER BY CRE_DT DESC', batch)
                continue
            if 'SP_SYS_NTC_INSERT' in batch:
                self.assertIn(', @NTC_CD', batch)
            else:
                self.assertRegex(batch, r'CHNL_CD\s*=\s*@CHNL_CD')
                self.assertRegex(batch, r'NTC_CD\s*=\s*@NTC_CD')
                self.assertRegex(batch, r'NTC_NO\s*=\s*@NTC_NO')
                self.assertRegex(batch, r'NTC_SEQ\s*=')
            if 'SP_SYS_NTC_FILE_' in batch:
                self.assertIn("NOT IN ('A', 'B', 'C')", batch)
            else:
                self.assertIn("NOT IN ('A', 'C')", batch)
            if 'SP_SYS_NTC_UPDATE' in batch:
                self.assertIn('@TIT_DESC    NVARCHAR(200)', batch)
                self.assertIn('@SUBJ_DESC   NVARCHAR(MAX)', batch)
                self.assertNotIn('SET NTC_CD', batch)
                self.assertIn('SELECT @@ROWCOUNT AS AFFECTED_ROWS', batch)


if __name__ == '__main__':
    unittest.main()
