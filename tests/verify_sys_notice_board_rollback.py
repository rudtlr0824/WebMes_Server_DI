"""Explicitly authorized SQL/API integration checks; default is read-only preflight.

Excluded from unittest discovery. Never deploys DDL or performs compensating DELETE.
"""
import argparse
import hashlib
import json
import re
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages')
from sqlalchemy import create_engine, event, text
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import Session
from app.db.session import engine, get_db

CHANNEL = 'C250915-SY'
NAMES = ['SP_SYS_NTC_INSERT','SP_SYS_NTC_DETAIL','SP_SYS_NTC_UPDATE','SP_SYS_NTC_DELETE',
         'SP_SYS_NTC_LIST','SP_SYS_NTC_FILE_UPDATE','SP_SYS_NTC_FILE_DELETE','SP_SYS_NTC_FILE_DOWNLOAD']


def canonical(sql):
    parts = re.findall(r"N?'(?:''|[^'])*'|--[^\r\n]*|/\*[\s\S]*?\*/|\[[^]]*\]|\w+|[^\s]", sql)
    parts = [p for p in parts if not p.startswith(('--','/*'))]
    parts = [p if p.startswith(("'", "N'")) else p.strip('[]').upper() for p in parts]
    if parts and parts[0] in ('CREATE','ALTER'):
        parts[0] = 'DEFINE'
    return parts


def fingerprint(db):
    rows = db.execute(text('SELECT * FROM dbo.TB_SYS_NTC ORDER BY CHNL_CD,NTC_CD,NTC_NO,NTC_SEQ')).mappings()
    return hashlib.sha256(json.dumps([dict(r) for r in rows],default=str,sort_keys=True).encode()).hexdigest()


def state(db):
    return dict(db.exec_driver_sql('SELECT @@SPID AS spid, @@TRANCOUNT AS tran_count, XACT_STATE() AS xact_state').mappings().one())


def preflight():
    source = (ROOT/'sql/alter_sys_notice_board_c.sql').read_text(encoding='utf-8')
    expected = {}
    for batch in re.split(r'^GO\s*$',source,flags=re.M):
        match = re.search(r'ALTER\s+PROCEDURE\s+(?:\[?dbo\]?\.)?\[?(SP_SYS_\w+)\]?',batch,re.I)
        if match:
            expected[match[1]] = batch[match.start():]
    with engine.connect() as db:
        out = dict(db.execute(text('SELECT DB_NAME() AS database_name, @@SERVERNAME AS server_name, ORIGINAL_LOGIN() AS login_name, USER_NAME() AS database_user')).mappings().one())
        if out['database_name'] != 'KSTD':
            raise RuntimeError('Wrong database')
        out['procedures'] = []
        for name in NAMES:
            definition = db.execute(text('SELECT OBJECT_DEFINITION(OBJECT_ID(:name))'),{'name':'dbo.'+name}).scalar_one()
            params = [dict(r) for r in db.execute(text('SELECT name,TYPE_NAME(user_type_id) AS type_name,max_length,precision,scale FROM sys.parameters WHERE object_id=OBJECT_ID(:name) ORDER BY parameter_id'),{'name':'dbo.'+name}).mappings()]
            out['procedures'].append({'name':name,'definition':definition,'parameters':params,
                'matches_reviewed_sql':bool(definition) and canonical(definition)==canonical(expected[name])})
        out['triggers'] = [dict(r) for r in db.execute(text("SELECT name,is_disabled FROM sys.triggers WHERE parent_id=OBJECT_ID('dbo.TB_SYS_NTC')")).mappings()]
        out['test_user'] = [dict(r) for r in db.execute(text("SELECT USR_ID,USR_N1ST_NM FROM dbo.TB_SYS_USR WHERE CHNL_CD=:channel AND USR_ID='SY'"),{'channel':CHANNEL}).mappings()]
        out['counts'] = [dict(r) for r in db.execute(text('SELECT NTC_CD,COUNT(*) AS row_count FROM dbo.TB_SYS_NTC WHERE CHNL_CD=:channel GROUP BY NTC_CD'),{'channel':CHANNEL}).mappings()]
        out['identity'] = str(db.execute(text("SELECT IDENT_CURRENT('dbo.TB_SYS_NTC')")).scalar_one())
        out['table_fingerprint'] = fingerprint(db)
        original = json.loads((ROOT/'docs/sys_notice_db.json').read_text(encoding='utf-8'))
        out['request_definitions_unchanged'] = all(
            db.execute(text('SELECT OBJECT_DEFINITION(OBJECT_ID(:name))'),{'name':'dbo.'+p['name']}).scalar_one()==p['definition']
            for p in original['procedures'] if p['name'].startswith('SP_SYS_RQST_'))
    return out


def require_safe(snapshot):
    assert all(p['matches_reviewed_sql'] for p in snapshot['procedures']), 'Applied definitions differ from reviewed SQL'
    assert not any(not t['is_disabled'] for t in snapshot['triggers']), 'Active trigger'
    assert len(snapshot['test_user'])==1 and snapshot['test_user'][0]['USR_N1ST_NM'], 'Missing test user/name'
    assert snapshot['request_definitions_unchanged'], 'Request definitions changed'


def sql_test(out):
    script = (ROOT/'sql/test_sys_notice_board_c_rollback.sql').read_text(encoding='utf-8')
    assert script.count('DECLARE @APPROVED_ROLLBACK_TEST BIT = 0;')==1
    script = script.replace('DECLARE @APPROVED_ROLLBACK_TEST BIT = 0;', 'DECLARE @APPROVED_ROLLBACK_TEST BIT = 1;')
    raw = engine.raw_connection()
    cursor = None
    try:
        raw.driver_connection.autocommit = True
        cursor = raw.cursor()
        cursor.execute('SELECT DB_NAME(), @@TRANCOUNT, @@SPID')
        db_name, transaction_count, spid = cursor.fetchone()
        assert db_name=='KSTD' and transaction_count==0
        out['spid'] = spid
        out['result_sets'] = []
        for batch in re.split(r'^GO\s*$',script,flags=re.M):
            if not batch.strip():
                continue
            cursor.execute(batch)
            while True:
                if cursor.description:
                    names = [c[0] for c in cursor.description]
                    out['result_sets'].append([dict(zip(names,r)) for r in cursor.fetchall()])
                if not cursor.nextset():
                    break
        assert any(r.get('result')=='ROLLBACK_OK' for rows in out['result_sets'] for r in rows)
        cursor.execute('SELECT @@TRANCOUNT, XACT_STATE()')
        out['final_transaction'] = list(cursor.fetchone())
        assert out['final_transaction']==[0,0]
    finally:
        if cursor is not None:
            cursor.execute('IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION')
            cursor.execute('SET IDENTITY_INSERT dbo.TB_SYS_NTC OFF')
            cursor.close()
        raw.rollback()
        raw.driver_connection.autocommit = False
        raw.close()


def api_test(out):
    from fastapi.testclient import TestClient
    from app.main import app
    from app.core.dependencies import get_current_user

    marker = 'NOTICE_API_'+uuid.uuid4().hex
    out['marker'] = marker
    out['cases'] = []
    out['api_sql_sessions'] = []
    out['created_numbers'] = []
    previous = app.dependency_overrides.copy()
    connection = engine.connect()
    outer = connection.begin()
    session = None

    def forbid_commit(conn):
        raise AssertionError('External connection commit forbidden')

    try:
        assert fingerprint(connection)==out['preflight']['table_fingerprint']
        assert connection.execute(text('SELECT COUNT(*) FROM dbo.TB_SYS_NTC WHERE TIT_DESC LIKE :marker'),{'marker':marker+'%'}).scalar_one()==0
        connection.exec_driver_sql('BEGIN TRANSACTION')
        initial = state(connection)
        assert initial['tran_count']>=1 and initial['xact_state']==1
        out['outer_transaction'] = initial
        event.listen(connection,'commit',forbid_commit)

        class VerifiedSession(Session):
            def execute(self, statement, *args, **kwargs):
                current = state(self.connection())
                assert current==initial and outer.is_active, 'Lost shared transaction'
                if str(statement).lstrip().upper().startswith('EXEC '):
                    out['api_sql_sessions'].append(current)
                    params = args[0] if args else kwargs.get('params',{})
                    sql = str(statement).upper()
                    # All write targets must be newly allocated test rows.
                    if any(word in sql for word in ('_UPDATE','_DELETE')):
                        assert int(params['ntc_no']) in out['created_numbers'], 'Attempt to modify an existing row'
                return super().execute(statement,*args,**kwargs)

        session = VerifiedSession(bind=connection,join_transaction_mode='rollback_only')
        session.commit()
        assert state(connection)==initial and outer.is_active
        out['session_commit_does_not_commit_outer'] = True
        app.dependency_overrides[get_db] = lambda: session
        identity = {'chnlCd':CHANNEL,'usrId':'SY'}
        app.dependency_overrides[get_current_user] = lambda: identity

        def req(client,label,method,url,status=200,**kwargs):
            assert state(connection)==initial
            response = client.request(method,url,**kwargs)
            entry = {'label':label,'method':method,'url':url,'status':response.status_code,
                     'transaction_after':state(connection)}
            if 'application/json' in response.headers.get('content-type',''):
                entry['response'] = response.json()
            else:
                entry['body_sha256'] = hashlib.sha256(response.content).hexdigest()
                entry['byte_length'] = len(response.content)
            out['cases'].append(entry)
            assert response.status_code==status,(label,response.status_code,response.text[:250])
            assert state(connection)==initial and outer.is_active
            if status==200 and 'response' in entry:
                assert entry['response']['rtnCd']=='OK',(label,entry['response'])
            return response

        def stored(no,code):
            return dict(connection.execute(text('SELECT NTC_CD,TIT_DESC,CONVERT(nvarchar(max),SUBJ_DESC) AS SUBJ_DESC,FILE_NM,NTC_FILE FROM dbo.TB_SYS_NTC WHERE CHNL_CD=:channel AND NTC_NO=:no AND NTC_SEQ=1 AND NTC_CD=:code'),{'channel':CHANNEL,'no':no,'code':code}).mappings().one())

        with TestClient(app,raise_server_exceptions=False) as client:
            for code in ('A','C'):
                body = {'titDesc':marker+code,'subjDesc':'한글 등록 내용', 'file_Nm':'','ntc_File':''}
                if code=='C':
                    body['ntcCd']='C'
                response = req(client,code+'_insert','POST','/sys/notice',json=body)
                no = response.json()['data']['ntcNo']
                out['created_numbers'].append(no)
                assert connection.execute(text('SELECT COUNT(*) FROM dbo.TB_SYS_NTC WHERE NTC_NO=:no'),{'no':no}).scalar_one()==1
                assert stored(no,code)['SUBJ_DESC']==body['subjDesc']

            a,c = out['created_numbers']
            for code in ('A','C'):
                r = req(client,code+'_list_all','GET','/sys/notice?ntcCd='+code)
                numbers = {item['ntcNo'] for item in r.json()['data']}
                expected = set(connection.execute(text('SELECT NTC_NO FROM dbo.TB_SYS_NTC WHERE CHNL_CD=:channel AND NTC_CD=:code'),{'channel':CHANNEL,'code':code}).scalars())
                assert numbers==expected
                assert (c in numbers)==(code=='C') and (a in numbers)==(code=='A')
            for code,no in (('A',a),('C',c)):
                r = req(client,code+'_detail','GET',f'/sys/notice/{no}')
                assert r.json()['data']['subjDesc']=='한글 등록 내용'
                req(client,code+'_update','PUT',f'/sys/notice/{no}',json={'ntcCd':code,'titDesc':marker+code,'subjDesc':'한글 수정 본문 가나다'})
                assert stored(no,code)['NTC_CD']==code and stored(no,code)['SUBJ_DESC']=='한글 수정 본문 가나다'
                for label,content in [('upload',b'first-content'),('replace',b'replacement-content')]:
                    req(client,code+'_file_'+label,'POST',f'/sys/notice/{no}/file',files={'file':('검증.txt',content)})
                    assert bytes(stored(no,code)['NTC_FILE'])==content
                r = req(client,code+'_detail_with_file','GET',f'/sys/notice/{no}?ntcCd={code}')
                link = r.json()['data']['downloadUrl']
                download = req(client,code+'_file_download','GET',link)
                assert download.content==b'replacement-content'
                req(client,code+'_file_delete','DELETE',f'/sys/notice/{no}/file')
                assert stored(no,code)['NTC_FILE'] is None
                req(client,code+'_file_missing','GET',link,status=404)
                req(client,code+'_type_mismatch','PUT',f'/sys/notice/{no}',status=404,
                    json={'ntcCd':'C' if code=='A' else 'A','titDesc':'wrong','subjDesc':'wrong'})

            # New B request fixture only; existing production B rows remain read-only.
            r = req(client,'B_insert','POST','/sys/request',json={'titDesc':marker+'B','subjDesc':'개발요청 검증'})
            b = r.json()['data']['ntcNo']
            out['created_numbers'].append(b)
            assert stored(b,'B')['NTC_CD']=='B'
            req(client,'B_detail','GET',f'/sys/request/{b}')
            req(client,'B_update','PUT',f'/sys/request/{b}',json={'titDesc':marker+'B','subjDesc':'개발요청 수정','ntcStsCd':'G'})
            r = req(client,'B_list','GET','/sys/request?fm_dt=2026-10-23&to_dt=2026-10-23')
            b_numbers = {item['ntcNo'] for item in r.json()['data']}
            assert b in b_numbers and a not in b_numbers and c not in b_numbers
            req(client,'B_file_upload','POST',f'/sys/request/{b}/file',files={'file':('request.txt',b'B-content')})
            download = req(client,'B_file_download','GET',f'/sys/request/{b}/download')
            assert download.content==b'B-content'
            req(client,'B_file_delete','DELETE',f'/sys/request/{b}/file')
            for method,suffix in [('GET',''),('PUT',''),('DELETE',''),('POST','/file'),('DELETE','/file'),('GET','/download')]:
                kwargs = {'json':{'titDesc':'wrong','subjDesc':'wrong'}} if method=='PUT' else {}
                if method=='POST':
                    kwargs['files']={'file':('wrong',b'wrong')}
                req(client,'B_notice_reject_'+method+suffix,method,f'/sys/notice/{b}'+suffix,status=404,**kwargs)
            assert stored(b,'B')['SUBJ_DESC']=='개발요청 수정'

            identity['chnlCd']='__NOTICE_REVIEW_OTHER__'
            for method,suffix in [('GET',''),('PUT',''),('DELETE',''),('POST','/file'),('DELETE','/file'),('GET','/download')]:
                kwargs = {'json':{'titDesc':'wrong','subjDesc':'wrong'}} if method=='PUT' else {}
                if method=='POST':
                    kwargs['files']={'file':('wrong',b'wrong')}
                req(client,'wrong_channel_'+method+suffix,method,f'/sys/notice/{c}'+suffix,status=404,**kwargs)
            identity['chnlCd']=CHANNEL
            for code,no in (('A',a),('C',c)):
                req(client,code+'_delete','DELETE',f'/sys/notice/{no}')
                req(client,code+'_deleted_detail','GET',f'/sys/notice/{no}',status=404)
            # Delete API exercised above; rollback must also remove this remaining B fixture.
            assert stored(b,'B')['SUBJ_DESC']=='개발요청 수정'
            out['pre_rollback_test_rows'] = connection.execute(text('SELECT COUNT(*) FROM dbo.TB_SYS_NTC WHERE TIT_DESC LIKE :marker'),{'marker':marker+'%'}).scalar_one()
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
        if session is not None:
            session.close()
        if outer.is_active:
            outer.rollback()
        # SQLAlchemy SELECT may start a new read transaction after rollback.
        # Read final transaction state without triggering that autobegin.
        driver = connection.connection.driver_connection
        driver.rollback()
        out['outer_rollback_completed'] = True
        driver.autocommit = True
        cursor = driver.cursor()
        try:
            # On this server, including @@SPID changes XACT_STATE() during the
            # diagnostic statement itself. Keep the transaction-only SELECT.
            cursor.execute('SELECT @@TRANCOUNT, XACT_STATE()')
            values = cursor.fetchone()
            out['after_rollback_transaction'] = {'spid':initial['spid'], 'tran_count':values[0], 'xact_state':values[1]}
            assert list(values)==[0,0]
        finally:
            cursor.close()
            driver.autocommit = False
            connection.close()
            out['test_connection_closed'] = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--execute-sql',action='store_true')
    mode.add_argument('--execute-api',action='store_true')
    args = parser.parse_args()
    label = 'sql' if args.execute_sql else 'api' if args.execute_api else 'preflight'
    out = {'verified_on':'2026-10-23','channel':CHANNEL,'mode':label}
    path = ROOT/f'docs/sys_notice_board_{label}_verification.json'
    try:
        out['preflight'] = preflight()
        require_safe(out['preflight'])
        if args.execute_sql:
            sql_test(out)
        elif args.execute_api:
            api_test(out)
        out['success'] = True
    except Exception as exc:
        out['success'] = False
        out['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        if args.execute_sql or args.execute_api:
            check_engine = create_engine(engine.url,poolclass=NullPool)
            with check_engine.connect() as check:
                out['after_fingerprint'] = fingerprint(check)
                out['existing_data_unchanged'] = out['after_fingerprint']==out.get('preflight',{}).get('table_fingerprint')
                if out.get('marker'):
                    out['residual_count'] = check.execute(text('SELECT COUNT(*) FROM dbo.TB_SYS_NTC WHERE TIT_DESC LIKE :marker'),{'marker':out['marker']+'%'}).scalar_one()
                elif out.get('result_sets'):
                    final = next((r for rows in out['result_sets'] for r in rows if r.get('result')=='ROLLBACK_OK'),None)
                    if final:
                        out['residual_count'] = check.execute(text('SELECT COUNT(*) FROM dbo.TB_SYS_NTC WHERE NTC_NO IN (:a,:c)'),{'a':final['a_number'],'c':final['c_number']}).scalar_one()
                out['separate_connection_spid'] = state(check)['spid']
                # Failed checks are reported without attempting cleanup of persisted rows.
                if not out['existing_data_unchanged'] or out.get('residual_count',0)!=0:
                    out['success'] = False
            check_engine.dispose()
            after = preflight()
            out['definitions_after_unchanged'] = [p['definition'] for p in after['procedures']]==[p['definition'] for p in out['preflight']['procedures']]
            out['identity_after'] = after['identity']
        path.write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
        print(json.dumps({k:v for k,v in out.items() if k not in ('preflight','result_sets','cases','api_sql_sessions')},ensure_ascii=False,default=str))


if __name__ == '__main__':
    main()
