"""Explicit opt-in API test, bound to one rollback-only external transaction.

Run inspect_qlt_jaju_write_db.py first to capture definitions for manual review.
This is deliberately excluded from unittest discovery.
"""
import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages')

from fastapi.testclient import TestClient
from sqlalchemy import event, text
from sqlalchemy.orm import Session
from app.main import app
from app.core.dependencies import get_current_user
from app.db.session import engine, get_db

CHANNEL = 'C250915-SY'
TARGET = "CHNL_CD=:channel AND ITM_CD='500-ITEM001' AND INSP_SELF_DT >= '2026-10-23' AND INSP_SELF_DT < '2026-10-25'"


def state(connection):
    return dict(connection.exec_driver_sql('SELECT @@SPID AS spid, @@TRANCOUNT AS tran_count, XACT_STATE() AS xact_state').mappings().one())


def count(connection):
    return connection.execute(text('SELECT COUNT(*) FROM dbo.TB_FPRF_SELF_INSP WHERE '+TARGET), {'channel':CHANNEL}).scalar_one()


def verify_definitions(connection, snapshot):
    assert connection.execute(text('SELECT DB_NAME()')).scalar_one() == 'KSTD'
    for name in ('SP_QLT_JAJU_INSERT','SP_QLT_JAJU_UPDATE','SP_QLT_JAJU_DTL','SP_QLT_JAJU_WORK_LIST'):
        actual = connection.execute(text('SELECT OBJECT_DEFINITION(OBJECT_ID(:name))'), {'name':'dbo.'+name}).scalar_one()
        assert actual and actual == snapshot[name]['definition'], 'Procedure changed since manual preflight: '+name
    # Stop if any trigger could add effects beyond the reviewed procedure body.
    assert connection.execute(text("SELECT COUNT(*) FROM sys.triggers WHERE parent_id=OBJECT_ID('dbo.TB_FPRF_SELF_INSP') AND is_disabled=0")).scalar_one() == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-rollback', action='store_true', help='Explicitly run the reviewed rollback-only API integration test')
    args = parser.parse_args()
    if not args.execute_rollback:
        print('No write executed. Read the script and current procedure definitions, then use --execute-rollback only for an authorized rollback test.')
        return

    snapshot = json.loads((ROOT / 'docs/qlt_jaju_write_db.json').read_text(encoding='utf-8'))
    output = {'verified_on':'2026-10-23', 'channel':CHANNEL, 'mode':'TestClient with real SQL Server, external rollback_only transaction', 'cases':{}, 'api_sql_sessions':[]}
    previous = app.dependency_overrides.copy()
    connection = engine.connect()
    outer = connection.begin()
    session = None
    rollback_done = False

    def forbid_commit(conn):
        raise AssertionError('External transaction commit is forbidden in this test')

    try:
        verify_definitions(connection, snapshot)
        assert count(connection) == 0, 'Existing target data: abort without writing'
        output['before_count'] = 0
        # SQLAlchemy begin() may be lazy at DBAPI level; explicitly establish
        # SQL Server's outer transaction before the procedure's nested BEGIN.
        connection.exec_driver_sql('BEGIN TRANSACTION')
        initial = state(connection)
        assert initial['tran_count'] >= 1 and initial['xact_state'] == 1
        output['outer_transaction'] = initial
        event.listen(connection, 'commit', forbid_commit)

        class VerifiedSession(Session):
            def execute(self, statement, *args, **kwargs):
                if str(statement).lstrip().upper().startswith('EXEC '):
                    actual = state(self.connection())
                    assert actual == initial, 'API lost its shared transaction'
                    output['api_sql_sessions'].append(actual)
                return super().execute(statement, *args, **kwargs)

        session = VerifiedSession(bind=connection, join_transaction_mode='rollback_only')
        assert state(session.connection()) == initial
        # Prove that the production service's Session.commit cannot reach the
        # external transaction before executing any write procedure.
        session.commit()
        assert outer.is_active and state(connection) == initial
        output['session_commit_does_not_commit_outer'] = True

        app.dependency_overrides[get_db] = lambda: session
        app.dependency_overrides[get_current_user] = lambda: {'chnlCd':CHANNEL,'usrId':'SY'}

        def request(client, label, method, payload, expected_code, expected_count):
            assert outer.is_active and state(connection) == initial
            response = client.request(method, '/qlt/jaju', json=payload)
            assert response.status_code == 200, (label, response.status_code)
            body = response.json()
            assert (body['rtnCd'], body['rowCount']) == (expected_code, expected_count), (label, body)
            assert outer.is_active and state(connection) == initial
            output['cases'][label] = {'method':method, 'url':'/qlt/jaju', 'request':payload, 'status':response.status_code, 'response':body, 'transaction_after':state(connection)}

        def row(seq):
            return dict(connection.execute(text('SELECT * FROM dbo.TB_FPRF_SELF_INSP WHERE '+TARGET+" AND INSP_SELF_CLSS_CD='A' AND CUST_ITM_CD='' AND INSP_SEQ=:seq"), {'channel':CHANNEL,'seq':seq}).mappings().one())

        base = {'itmCd':'500-ITEM001','custItmCd':'','gbn':'A','inspDt':'2026-10-23'}
        with TestClient(app, raise_server_exceptions=False) as client:
            request(client, 'missing_target', 'PUT', {**base,'inspSeq':'1','inspSelfDt':'2026-10-23'}, 'NG', 0)
            drawings = connection.execute(text("SELECT COUNT(*) FROM dbo.TB_FPRF_CD_INSP_ITM_MAPG WHERE CHNL_CD=:channel AND ITM_CD='500-ITEM001'"), {'channel':CHANNEL}).scalar_one()
            assert drawings == 0
            output['drawing_count'] = drawings
            request(client, 'insert_without_drawing', 'POST', base, 'OK', 2)
            assert count(connection) == 2
            assert row(1)['INSP_SELF_VAL'] is None
            assert row(2)['INSP_SELF_VAL'] == Decimal('0')
            request(client, 'duplicate_insert', 'POST', base, 'NG', 0)

            qualitative = {**base,'inspSeq':'1','inspSelfDt':'2026-10-23'}
            quantitative = {**base,'inspSeq':'2','inspSelfDt':'2026-10-23'}
            for i, (ok, cfm, value) in enumerate(zip(['Y','Y','N','Y','N'], ['Y','Y','N','Y','N'], ['1.2000','1.2500','1.1800','1.2100','1.2200']), 1):
                suffix = str(i) if i > 1 else ''
                qualitative.update({'inspSelfVal'+suffix:None, 'okFlg'+suffix:ok,'cfmFlg'+suffix:cfm})
                quantitative.update({'inspSelfVal'+suffix:value, 'okFlg'+suffix:'','cfmFlg'+suffix:'Y'})
            request(client, 'qualitative_update', 'PUT', qualitative, 'OK', 1)
            result = row(1)
            for i in range(1, 6):
                suffix = '_'+str(i) if i > 1 else ''
                field_suffix = str(i) if i > 1 else ''
                assert result['OK_FLG'+suffix] == qualitative['okFlg'+field_suffix]
                assert result['CFM_FLG'+suffix] == qualitative['cfmFlg'+field_suffix]
                assert result['INSP_SELF_VAL'+suffix] is None
            output['cases']['qualitative_update']['stored_row'] = result
            request(client, 'quantitative_update', 'PUT', quantitative, 'OK', 1)
            result = row(2)
            for i in range(1, 6):
                suffix = '_'+str(i) if i > 1 else ''
                field_suffix = str(i) if i > 1 else ''
                assert result['INSP_SELF_VAL'+suffix] == Decimal(quantitative['inspSelfVal'+field_suffix])
                assert result['OK_FLG'+suffix] == '' and result['CFM_FLG'+suffix] == 'Y'
            output['cases']['quantitative_update']['stored_row'] = result

            for tp in ('S','N'):
                response = client.get('/qlt/jaju-dtl', params={'itmCd':'500-ITEM001','inspSelfClssCd':'A','inspSelfDt':'2026-10-23','inspTpCd':tp})
                assert response.status_code == 200
                body = response.json()
                assert len(body['data']) == 1 and body['data'][0]['inspHisFlg'] == 'Y'
                output['cases']['detail_'+tp] = {'status':response.status_code,'response':body}

            sparse = {**base,'inspSeq':'2','inspSelfDt':'2026-10-23','inspSelfVal':'1.3000'}
            request(client, 'sparse_update_resets_omitted_values', 'PUT', sparse, 'OK', 1)
            result = row(2)
            for i in range(2, 6):
                assert result['INSP_SELF_VAL_'+str(i)] is None
            for i in range(1, 6):
                suffix = '_'+str(i) if i > 1 else ''
                assert result['OK_FLG'+suffix] == '' and result['CFM_FLG'+suffix] == 'N'
            output['cases']['sparse_update_resets_omitted_values']['stored_row'] = result

            move = {**quantitative,'inspSelfDt':'2026-10-24'}
            request(client, 'different_target_and_new_dates', 'PUT', move, 'OK', 1)
            result = row(2)
            assert str(result['INSP_SELF_DT'])[:10] == '2026-10-24'
            output['cases']['different_target_and_new_dates']['stored_row'] = result
        verify_definitions(connection, snapshot)
        output['definitions_unchanged'] = True
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
        if session is not None:
            session.close()
        if outer.is_active:
            outer.rollback()
            rollback_done = True
        connection.close()
        # Fresh connection checks persistence after rollback, never performs
        # compensating DELETE or commits any test data.
        with engine.connect() as check:
            output['after_count'] = count(check)
            assert output['after_count'] == 0, 'Unexpected target data after rollback; inspect manually, do not delete'
        output['outer_rollback_completed'] = rollback_done

    assert rollback_done
    path = ROOT / 'docs/qlt_jaju_write_rollback_verification.json'
    path.write_text(json.dumps(output, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    print({'cases':len(output['cases']), 'before_count':output['before_count'], 'after_count':output['after_count'], 'outer_rollback_completed':rollback_done})


if __name__ == '__main__':
    main()
