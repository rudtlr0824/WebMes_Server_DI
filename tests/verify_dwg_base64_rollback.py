"""Explicit drawing integration verification; default execution is read-only.

Not collected by unittest discovery. Never applies DDL or compensating DELETE.
The --execute-api flag is reserved for separately approved rollback tests.
"""
import argparse
import base64
import hashlib
import importlib
import json
import re
import sys
import uuid
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# Same installed TestClient dependency fallback as the notice verification runner.
sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages')

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool
from app.db.session import engine, get_db

CHANNEL = 'C250915-SY'
FAMILIES = (
    dict(name='item', stem='dwg_itm_dwg_dtl', prefix='dwg', key='itm_cd',
         seq='itm_dwg_seq', table='TB_CD_ITM_DWG_RVIS', column='ITM_CD',
         parent='TB_CD_ITM', parent_key='ITM_CD', path='/dwg/itm/dwg/dtl'),
    dict(name='sop', stem='dwg_itm_sop', prefix='wrk_doc', key='itm_cd',
         seq='itm_wrk_doc_seq', table='TB_CD_ITM_WRK_DOC_RVIS', column='ITM_CD',
         parent='TB_CD_ITM', parent_key='ITM_CD', path='/dwg/itm/sop'),
    dict(name='mold', stem='dwg_mold_dwg', prefix='mold', key='mold_no',
         seq='itm_mold_seq', table='TB_CD_ITM_MOLD_RVIS', column='MOLD_CD',
         parent='TB_PROD_MOLD_CD', parent_key='MOLD_NO', path='/dwg/mold/dwg'),
    dict(name='equipment', stem='dwg_eq_dwg', prefix='eq', key='prod_eq_no',
         seq='itm_eq_seq', table='TB_CD_ITM_EQ_RVIS', column='EQ_CD',
         parent='TB_PROD_EQ', parent_key='PROD_EQ_NO', path='/dwg/eq/dwg'),
)
WATCH_TABLES = sorted({f['table'] for f in FAMILIES} |
                      {f['parent'] for f in FAMILIES} | {'TB_SYS_NTC'})


def scalar_json(value):
    if isinstance(value, (bytes, bytearray, memoryview)):
        return {'binary_hex': bytes(value).hex()}
    return str(value)


def fingerprint(db, table):
    # Order-independent row hashes cover all columns, including binary content.
    hashes = []
    for row in db.execute(text(f'SELECT * FROM dbo.{table}')).mappings():
        encoded = json.dumps(dict(row), default=scalar_json, sort_keys=True,
                             ensure_ascii=False).encode('utf-8')
        hashes.append(hashlib.sha256(encoded).digest())
    return {'rows': len(hashes), 'sha256': hashlib.sha256(b''.join(sorted(hashes))).hexdigest()}


def fetch(db, sql, params=None):
    return [dict(row) for row in db.execute(text(sql), params or {}).mappings()]


def preflight():
    with engine.connect() as db:
        out = fetch(db, 'SELECT DB_NAME() AS database_name, @@SERVERNAME AS server_name, '
                        'ORIGINAL_LOGIN() AS login_name, USER_NAME() AS database_user')[0]
        assert out['database_name'] == 'KSTD', 'Unexpected database; abort'
        out.update(channel=CHANNEL, database_writes=False, ddl_applied=False, families=[])
        for f in FAMILIES:
            item = dict(f)
            params = {'object': 'dbo.' + f['table']}
            item['columns'] = fetch(db, '''
                SELECT c.name, TYPE_NAME(c.user_type_id) AS type_name, c.max_length,
                       c.is_nullable, c.is_identity, c.is_computed, dc.definition AS default_definition
                FROM sys.columns c LEFT JOIN sys.default_constraints dc ON dc.object_id=c.default_object_id
                WHERE c.object_id=OBJECT_ID(:object) ORDER BY c.column_id
            ''', params)
            item['triggers'] = fetch(db, '''
                SELECT t.name,t.is_disabled,m.definition FROM sys.triggers t
                LEFT JOIN sys.sql_modules m ON m.object_id=t.object_id
                WHERE t.parent_id=OBJECT_ID(:object)
            ''', params)
            item['foreign_keys'] = fetch(db, '''
                SELECT fk.name,OBJECT_NAME(fk.parent_object_id) AS parent_table,
                       pc.name AS parent_column,OBJECT_NAME(fk.referenced_object_id) AS referenced_table,
                       rc.name AS referenced_column,fk.is_disabled,fk.is_not_trusted,
                       fk.delete_referential_action_desc,fk.update_referential_action_desc
                FROM sys.foreign_keys fk JOIN sys.foreign_key_columns fc ON fc.constraint_object_id=fk.object_id
                JOIN sys.columns pc ON pc.object_id=fc.parent_object_id AND pc.column_id=fc.parent_column_id
                JOIN sys.columns rc ON rc.object_id=fc.referenced_object_id AND rc.column_id=fc.referenced_column_id
                WHERE fk.parent_object_id=OBJECT_ID(:object) OR fk.referenced_object_id=OBJECT_ID(:object)
            ''', params)
            item['check_constraints'] = fetch(db, '''
                SELECT name,definition,is_disabled FROM sys.check_constraints
                WHERE parent_object_id=OBJECT_ID(:object)
            ''', params)
            item['parents'] = fetch(db, f'''
                SELECT TOP (3) p.{f['parent_key']} AS code
                FROM dbo.{f['parent']} p WHERE p.CHNL_CD=:channel
                ORDER BY p.{f['parent_key']}
            ''', {'channel': CHANNEL})
            item['procedures'] = []
            for action in ('INS', 'UPD', 'LIST', 'DEL'):
                name = 'SP_' + f['stem'].upper() + '_' + action
                definition = db.execute(text('SELECT OBJECT_DEFINITION(OBJECT_ID(:object))'),
                                        {'object': 'dbo.' + name}).scalar_one()
                assert definition, 'Procedure missing: ' + name
                service = ROOT / f"app/services/dwg/{f['stem']}_{action.lower()}_service.py"
                source = service.read_text(encoding='utf-8')
                call = re.search(r'EXEC dbo\.' + name + r'\b([\s\S]*?);', source)
                assert call, 'Service procedure call not found: ' + name
                called_params = re.findall(r'@(\w+)\s*=\s*\?', call[1])
                actual_params = fetch(db, '''
                    SELECT name,TYPE_NAME(user_type_id) AS type_name,max_length,precision,scale
                    FROM sys.parameters WHERE object_id=OBJECT_ID(:object) ORDER BY parameter_id
                ''', {'object': 'dbo.' + name})
                match = [p['name'].lstrip('@').upper() for p in actual_params] == called_params
                clean = re.sub(r"N?'(?:''|[^'])*'|--[^\r\n]*|/\*[\s\S]*?\*/", '', definition)
                controls = re.findall(r'\b(?:BEGIN\s+TRAN(?:SACTION)?|COMMIT|ROLLBACK|SAVE\s+TRAN(?:SACTION)?|EXEC(?:UTE)?|NEXT\s+VALUE)\b', clean, re.I)
                item['procedures'].append(dict(name=name, definition=definition,
                    definition_sha256=hashlib.sha256(definition.encode()).hexdigest(),
                    parameters=actual_params, service_parameter_match=match,
                    transaction_or_nested_execution_tokens=controls))
            out['families'].append(item)
        out['test_user'] = fetch(db, 'SELECT USR_ID,USR_N1ST_NM FROM dbo.TB_SYS_USR '
                                    "WHERE CHNL_CD=:channel AND USR_ID='SY'", {'channel': CHANNEL})
        out['fingerprints'] = {table: fingerprint(db, table) for table in WATCH_TABLES}
        out['blockers'] = []
        for f in out['families']:
            if not f['parents']:
                out['blockers'].append(f['name'] + ': no existing parent in test channel')
            if any(not t['is_disabled'] for t in f['triggers']):
                out['blockers'].append(f['name'] + ': active trigger requires review')
            if any(p['transaction_or_nested_execution_tokens'] for p in f['procedures']):
                out['blockers'].append(f['name'] + ': transaction/nested execution requires review')
            if not all(p['service_parameter_match'] for p in f['procedures']):
                out['blockers'].append(f['name'] + ': procedure parameter mismatch')
        if not out['test_user']:
            out['blockers'].append('Missing SY test user')
    return out


def transaction_state(raw):
    cursor = raw.cursor()
    try:
        cursor.execute('SELECT @@TRANCOUNT, XACT_STATE()')
        return list(cursor.fetchone())
    finally:
        cursor.close()


class GuardedRaw:
    """Test-only adapter: delegate real SQL, never delegate service commit/rollback."""

    def __init__(self, raw, check, marker, parents, allow_writes=False):
        self.raw = raw
        self.check = check
        self.marker = marker
        self.parents = parents
        self.allow_writes = allow_writes
        self.created = set()
        self.calls = []
        self.suppressed_commits = 0
        self.insert_count = 0

    def commit(self):
        self.check()
        self.suppressed_commits += 1
        # Session.commit rollback_only and the SQLAlchemy commit event alone do
        # not intercept a raw DBAPI commit. This adapter deliberately does.
        self.check()

    def rollback(self):
        # Any unexpected service rollback aborts the run. The real outer
        # rollback always occurs in api_test's finally block.
        raise RuntimeError('Service attempted rollback; abort whole integration run')

    def cursor(self):
        return GuardedCursor(self, self.raw.cursor())


class GuardedCursor:
    def __init__(self, guard, cursor):
        self.guard = guard
        self.cursor = cursor

    def execute(self, sql, params):
        g = self.guard
        g.check()
        match = re.search(r'^\s*EXEC dbo\.(\w+)\s+([\s\S]*?);\s*$', sql, re.I)
        if match:
            name = match[1].upper()
            f = next((f for f in FAMILIES if name.startswith('SP_' + f['stem'].upper() + '_')), None)
            assert f is not None, 'Unreviewed procedure'
            action = name.rsplit('_', 1)[-1]
            assert action in ('INS', 'UPD', 'LIST', 'DEL')
            names = re.findall(r'@(\w+)\s*=\s*\?', match[2])
            assert len(names) == len(params)
            bound = dict(zip(names, params))
            assert bound['CHNL_CD'] == CHANNEL
            key_param = 'MOLD_NO' if f['name'] == 'mold' else f['key'].upper()
            assert bound[key_param] == g.parents[f['name']]
            if action != 'LIST':
                assert g.allow_writes, 'Read-only rehearsal forbids writes'
                if action == 'INS':
                    assert g.insert_count < 12, 'Approved 12-row scope exceeded'
                    assert bound[f['prefix'].upper() + '_NM'].startswith(g.marker)
                    assert bound['CRE_USR_ID'] == bound['UPD_USR_ID'] == 'SY'
                    g.insert_count += 1
                else:
                    target = (f['name'], bound[key_param], int(bound[f['seq'].upper()]))
                    assert target in g.created, 'Attempt to modify/delete an existing row'
                    if action == 'UPD':
                        assert bound['UPD_USR_ID'] == 'SY'
            g.calls.append({'procedure': name, 'action': action})
        else:
            # Only the exact preservation SELECT used by the reviewed PUT service.
            f = next((f for f in FAMILIES if re.search(r'FROM\s+dbo\.' + f['table'] + r'\s', sql, re.I)), None)
            assert f is not None and sql.lstrip().upper().startswith('SELECT ')
            assert 'WITH (UPDLOCK, HOLDLOCK)' in sql
            assert f"WHERE CHNL_CD = ? AND {f['column']} = ? AND {f['seq'].upper()} = ?" in sql
            assert len(params) == 3 and params[0] == CHANNEL
            assert (f['name'], params[1], int(params[2])) in g.created
            assert g.allow_writes
            g.calls.append({'preservation_select': f['table']})
        self.cursor.execute(sql, params)
        return self

    @property
    def description(self):
        return self.cursor.description

    def fetchall(self):
        return self.cursor.fetchall()

    def fetchone(self):
        return self.cursor.fetchone()

    def nextset(self):
        return self.cursor.nextset()

    def close(self):
        return self.cursor.close()


def api_test(snapshot, execute=False):
    """Real SQL and TestClient; execute=False is a no-write transaction rehearsal."""
    from fastapi.testclient import TestClient
    from app.main import app
    from app.core.dependencies import get_current_user

    assert not snapshot['blockers'], snapshot['blockers']
    assert all(not f['foreign_keys'] and not any(c['is_identity'] for c in f['columns'])
               for f in snapshot['families']), 'FK/identity scope needs review'
    parents = {f['name']: f['parents'][0]['code'] for f in snapshot['families']}
    out = dict(mode='approved_rollback' if execute else 'read_only_rehearsal',
               marker='DWG64_' + uuid.uuid4().hex, parents=parents, cases=[],
               byte_comparisons=[], database_writes=execute, ddl_applied=False)
    previous = app.dependency_overrides.copy()
    connection = engine.connect()
    outer = connection.begin()
    raw = connection.connection.driver_connection
    session = None
    initial = None
    guard = None
    listener_installed = False

    def forbid_commit(_):
        raise AssertionError('External SQLAlchemy commit forbidden')

    try:
        assert connection.execute(text('SELECT DB_NAME()')).scalar_one() == 'KSTD'
        for f in snapshot['families']:
            for proc in f['procedures']:
                current = connection.execute(text('SELECT OBJECT_DEFINITION(OBJECT_ID(:p))'),
                                             {'p': 'dbo.' + proc['name']}).scalar_one()
                assert current == proc['definition'], 'Definition changed after preflight'
        connection.exec_driver_sql('BEGIN TRANSACTION')
        initial = transaction_state(raw)
        assert initial[0] > 0 and initial[1] == 1
        c = raw.cursor()
        c.execute('SELECT @@SPID')
        out['spid'] = c.fetchone()[0]
        c.close()
        out['outer_transaction'] = initial
        event.listen(connection, 'commit', forbid_commit)
        listener_installed = True

        def check():
            assert outer.is_active and transaction_state(raw) == initial, 'Shared transaction lost'

        guard = GuardedRaw(raw, check, out['marker'], parents, allow_writes=execute)

        class VerifiedSession(Session):
            def connection(self, *args, **kwargs):
                actual = super().connection(*args, **kwargs)
                assert actual is connection
                check()
                return SimpleNamespace(connection=guard)

        session = VerifiedSession(bind=connection, join_transaction_mode='rollback_only')
        session.connection()
        session.commit()
        check()
        guard.commit()
        out['session_and_dbapi_commit_probes_preserved_transaction'] = True
        app.dependency_overrides[get_db] = lambda: session
        app.dependency_overrides[get_current_user] = lambda: {'chnlCd': CHANNEL, 'usrId': 'SY'}

        def req(client, label, method, url, expected=200, **kwargs):
            check()
            response = client.request(method, url, **kwargs)
            check()
            out['cases'].append(dict(label=label, method=method, url=url,
                                     expected=expected, status=response.status_code,
                                     transaction_after=transaction_state(raw)))
            assert response.status_code == expected, (label, response.status_code, response.text)
            return response.json()

        def compare(client, f, code, seq, expected, expected_name, stage):
            result = req(client, stage, 'GET', f['path'] + '/list', params={f['key']: code})
            item = next(item for item in result['items'] if item[f['seq']] == seq)
            actual = base64.b64decode(item[f['prefix'] + '_file'], validate=True)
            params = {'c': CHANNEL, 'k': code, 's': seq}
            row = connection.execute(text(f"SELECT * FROM dbo.{f['table']} WHERE CHNL_CD=:c "
                                          f"AND {f['column']}=:k AND {f['seq'].upper()}=:s"), params).mappings().one()
            stored = bytes(row[f['prefix'].upper() + '_FILE'])
            assert actual == stored == expected
            assert item[f['prefix'] + '_file_nm'] == expected_name
            assert row[f['prefix'].upper() + '_FILE_NM'] == expected_name
            assert row['CRE_USR_ID'] == row['UPD_USR_ID'] == 'SY'
            out['byte_comparisons'].append(dict(family=f['name'], seq=seq, stage=stage,
                byte_length=len(expected), input_sha256=hashlib.sha256(expected).hexdigest(),
                database_sha256=hashlib.sha256(stored).hexdigest(),
                response_sha256=hashlib.sha256(actual).hexdigest(), equal=True))

        files = (
            ('pdf', b'%PDF-1.4\n%\xff\x00\x80\n%%EOF\n'),
            ('png', base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j6VQAAAAASUVORK5CYII=')),
            ('dwg', b'AC1032\x00\xff\xfe\x80' + bytes(range(256))),
        )
        out['fixtures'] = [{'extension': ext, 'byte_length': len(data),
                            'sha256': hashlib.sha256(data).hexdigest()} for ext, data in files]
        with TestClient(app) as client:
            for f in FAMILIES:
                code = parents[f['name']]
                if not execute:
                    req(client, f['name'] + '_read_only', 'GET', f['path'] + '/list', params={f['key']: code})
                    p = f['prefix']
                    target = {f['key']: code, f['seq']: 2147483000}
                    body = {f['key']: code, p + '_nm': out['marker'],
                            p + '_file': 'SGVsbG8=', p + '_file_nm': 'sample.txt',
                            p + '_rmk': out['marker'], 'delt_flg': 'N'}
                    for field in (p + '_file', p + '_file_nm', p + '_nm', p + '_rmk', 'delt_flg'):
                        before_calls = len(guard.calls)
                        req(client, 'readonly_null_' + field, 'PUT', f['path'] + '/update', expected=422,
                            json=dict(target, **{field: None}))
                        assert len(guard.calls) == before_calls
                    for method, suffix in (('POST', '/create'), ('PUT', '/update')):
                        before_calls = len(guard.calls)
                        req(client, 'readonly_invalid_' + method, method, f['path'] + suffix, expected=422,
                            json=dict(body, **target, **{p + '_file': 'invalid!'}))
                        assert len(guard.calls) == before_calls
                    if f['name'] == 'mold':
                        for field in ('mold_no', 'mold_nm', 'mold_file_nm', 'mold_rmk'):
                            for null in (False, True):
                                invalid = dict(body)
                                if null:
                                    invalid[field] = None
                                else:
                                    del invalid[field]
                                before_calls = len(guard.calls)
                                req(client, 'readonly_required_' + field, 'POST', f['path'] + '/create',
                                    expected=422, json=invalid)
                                assert len(guard.calls) == before_calls
                    continue
                # Serialize sequence allocation for this existing parent scope.
                base_seq = connection.execute(text(
                    f"SELECT ISNULL(MAX({f['seq'].upper()}),0) FROM dbo.{f['table']} WITH (UPDLOCK,HOLDLOCK) "
                    f"WHERE CHNL_CD=:c AND {f['column']}=:k"), {'c': CHANNEL, 'k': code}).scalar_one()
                for index, (ext, data) in enumerate(files):
                    p = f['prefix']
                    body = {f['key']: code, p + '_nm': out['marker'] + '_' + f['name'] + '_' + ext,
                            p + '_file': base64.b64encode(data).decode('ascii'),
                            p + '_file_nm': out['marker'] + '.' + ext,
                            p + '_rmk': out['marker'], 'delt_flg': 'N'}
                    created = req(client, f['name'] + '_' + ext + '_post', 'POST', f['path'] + '/create', json=body)
                    assert created['rtn_cd'] == '00'
                    seq = int(created[f['seq']])
                    assert seq == int(base_seq) + index + 1
                    guard.created.add((f['name'], code, seq))
                    target = {f['key']: code, f['seq']: seq}
                    compare(client, f, code, seq, data, body[p + '_file_nm'], 'post_get_' + ext)
                    replacement_ext, replacement = files[(index + 1) % len(files)]
                    replacement_name = out['marker'] + '_replacement.' + replacement_ext
                    req(client, 'replace_' + ext, 'PUT', f['path'] + '/update', json=dict(target, **{
                        p + '_file': base64.b64encode(replacement).decode('ascii'),
                        p + '_file_nm': replacement_name}))
                    compare(client, f, code, seq, replacement, replacement_name, 'replacement_get_' + ext)
                    req(client, 'omit_file_' + ext, 'PUT', f['path'] + '/update', json=dict(target, **{p + '_rmk': '비고 수정'}))
                    compare(client, f, code, seq, replacement, replacement_name, 'omitted_file_get_' + ext)
                    renamed = out['marker'] + '_renamed.' + replacement_ext
                    req(client, 'rename_only_' + ext, 'PUT', f['path'] + '/update', json=dict(target, **{p + '_file_nm': renamed}))
                    compare(client, f, code, seq, replacement, renamed, 'rename_get_' + ext)
                    req(client, 'omit_all_' + ext, 'PUT', f['path'] + '/update', json=target)
                    compare(client, f, code, seq, replacement, renamed, 'omitted_all_get_' + ext)
                    if index == 0:
                        for field in (p + '_file', p + '_file_nm', p + '_nm', p + '_rmk', 'delt_flg'):
                            before_calls = len(guard.calls)
                            req(client, 'null_' + field, 'PUT', f['path'] + '/update', expected=422,
                                json=dict(target, **{field: None}))
                            assert len(guard.calls) == before_calls
                        for method, suffix in (('POST', '/create'), ('PUT', '/update')):
                            before_calls = len(guard.calls)
                            req(client, 'invalid_base64_' + method, method, f['path'] + suffix, expected=422,
                                json=dict(body, **target, **{p + '_file': 'invalid!'}))
                            assert len(guard.calls) == before_calls
                        if f['name'] == 'mold':
                            for field in ('mold_no', 'mold_nm', 'mold_file_nm', 'mold_rmk'):
                                for null in (False, True):
                                    invalid = dict(body)
                                    if null:
                                        invalid[field] = None
                                    else:
                                        del invalid[field]
                                    before_calls = len(guard.calls)
                                    req(client, 'required_' + field, 'POST', f['path'] + '/create', expected=422, json=invalid)
                                    assert len(guard.calls) == before_calls
                    if index < 2:
                        deleted = req(client, 'delete_' + ext, 'DELETE', f['path'] + '/delete', json=target)
                        assert deleted['rtn_cd'] == '00'
                        listing = req(client, 'deleted_get_' + ext, 'GET', f['path'] + '/list', params={f['key']: code})
                        assert not any(item[f['seq']] == seq for item in listing['items'])
                        remaining = connection.execute(text(f"SELECT COUNT(*) FROM dbo.{f['table']} "
                            f"WHERE CHNL_CD=:c AND {f['column']}=:k AND {f['seq'].upper()}=:s"),
                            {'c': CHANNEL, 'k': code, 's': seq}).scalar_one()
                        assert remaining == 0
        out['created_rows'] = sorted(guard.created)
        out['suppressed_dbapi_commits'] = guard.suppressed_commits
        out['sql_calls'] = guard.calls
        out['new_rows_before_rollback'] = sum(connection.execute(text(
            f"SELECT COUNT(*) FROM dbo.{f['table']} WHERE LEFT({f['prefix'].upper()}_NM,LEN(:m))=:m"),
            {'m': out['marker']}).scalar_one() for f in FAMILIES)
        assert out['new_rows_before_rollback'] == (4 if execute else 0)
        out['api_checks_passed'] = True
    except Exception as exc:
        out['error'] = repr(exc)
        out['api_checks_passed'] = False
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
        try:
            if outer.is_active:
                outer.rollback()
            else:
                raw.rollback()
            if session is not None:
                session.close()
            raw.autocommit = True
            out['final_transaction'] = transaction_state(raw)
            assert out['final_transaction'] == [0, 0]
            # Keep the first physical connection leased while opening a second,
            # so neither SQLAlchemy nor ODBC pooling can reuse that connection.
            check_engine = create_engine(engine.url, poolclass=NullPool)
            try:
                with check_engine.connect() as check_db:
                    out['postcheck_spid'] = check_db.execute(text('SELECT @@SPID')).scalar_one()
                    assert out['postcheck_spid'] != out['spid']
                    out['residual_rows'] = {f['name']: check_db.execute(text(
                        f"SELECT COUNT(*) FROM dbo.{f['table']} WHERE LEFT({f['prefix'].upper()}_NM,LEN(:m))=:m"),
                        {'m': out['marker']}).scalar_one() for f in FAMILIES}
                    out['final_fingerprints'] = {t: fingerprint(check_db, t) for t in WATCH_TABLES}
                    out['fingerprints_unchanged'] = out['final_fingerprints'] == snapshot['fingerprints']
                    out['definitions_unchanged'] = all(check_db.execute(text(
                        'SELECT OBJECT_DEFINITION(OBJECT_ID(:p))'), {'p': 'dbo.' + p['name']}).scalar_one() == p['definition']
                        for f in snapshot['families'] for p in f['procedures'])
                    assert not any(out['residual_rows'].values())
                    assert out['fingerprints_unchanged'] and out['definitions_unchanged']
            finally:
                check_engine.dispose()
        except Exception as exc:
            out['cleanup_error'] = repr(exc)
        finally:
            if listener_installed:
                event.remove(connection, 'commit', forbid_commit)
            try:
                raw.autocommit = False
            finally:
                connection.close()
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-api', action='store_true', help='Separately approved rollback scope only')
    parser.add_argument('--approved-rollback-scope', default='', help='Required exact scope: C250915-SY:12-new-drawing-rows')
    parser.add_argument('--rehearse', action='store_true', help='Read-only GET and commit-interception rehearsal')
    args = parser.parse_args()
    assert not (args.execute_api and args.rehearse), 'Choose one mode'
    if args.execute_api:
        assert args.approved_rollback_scope == CHANNEL + ':12-new-drawing-rows', 'Explicit reviewed scope required'
    snapshot = preflight()
    (ROOT / 'docs/dwg_base64_integration_preflight.json').write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2, default=scalar_json) + '\n', encoding='utf-8')
    print(json.dumps({'database': snapshot['database_name'], 'blockers': snapshot['blockers'],
                      'families': len(snapshot['families']), 'writes': False}, ensure_ascii=False))
    if args.execute_api or args.rehearse:
        result = api_test(snapshot, execute=args.execute_api)
        name = 'api' if args.execute_api else 'rehearsal'
        (ROOT / f'docs/dwg_base64_integration_{name}.json').write_text(
            json.dumps(result, ensure_ascii=False, indent=2, default=scalar_json) + '\n', encoding='utf-8')
        print(json.dumps({k: result.get(k) for k in ('mode', 'api_checks_passed', 'final_transaction',
            'residual_rows', 'fingerprints_unchanged', 'error', 'cleanup_error')}, ensure_ascii=False))
        assert result.get('api_checks_passed') and 'cleanup_error' not in result


if __name__ == '__main__':
    main()
