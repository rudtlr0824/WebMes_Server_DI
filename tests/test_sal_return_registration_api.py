import json
import unittest
from copy import deepcopy
from decimal import Decimal
from types import SimpleNamespace
import pyodbc
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.schemas.sal.sal_rtn_ins_schema import SalRtnInsReq


class FakeCursor:
    def __init__(self):
        self.description = [(n,) for n in ['RTN_CD','RTN_NO','RTN_SEQ','RTN_ST','RTN_QTY']]
        self.rows = [('OK','QC261021-0001',1,'R',Decimal('1.12345'))]
        self.calls = []
        self.error = self.deferred_error = None
        self.closed = False
    def execute(self, sql, params):
        self.calls.append((sql, params))
        if self.error: raise self.error
    def fetchall(self): return self.rows
    def nextset(self):
        if self.deferred_error: raise self.deferred_error
        if self.description is None:
            self.description = [('RTN_CD',),('RTN_NO',),('RTN_SEQ',),('RTN_ST',),('RTN_QTY',)]
            return True
        return False
    def close(self): self.closed = True


class FakeDb:
    def __init__(self):
        self.cur = FakeCursor()
        self.commits = self.rollbacks = 0
        self.calls = []
        self.rows = []
    def connection(self): return SimpleNamespace(connection=SimpleNamespace(cursor=lambda:self.cur))
    def commit(self): self.commits += 1
    def rollback(self): self.rollbacks += 1
    def execute(self, sql, params):
        self.calls.append((str(sql),params))
        return SimpleNamespace(mappings=lambda:SimpleNamespace(all=lambda:self.rows))


class ReturnApiTests(unittest.TestCase):
    def setUp(self):
        self.db=FakeDb()
        self.user={'chnlCd':'C250915-SY','usrId':'SY'}
        self.previous=app.dependency_overrides.copy()
        app.dependency_overrides[get_db]=lambda:self.db
        app.dependency_overrides[get_current_user]=lambda:self.user
        self.client=TestClient(app,raise_server_exceptions=False)
        self.base='/inaud/sal/return'
        self.item=self.base+'/QC261021-0001/1'
        self.payload={'rtnDt':'2026-10-21','areaCd':'100','coNo':'PRS-C001','details':[{'orgInsrlNo':'O261020-0001','orgInsrlSeq':1,'rtnQty':'1.12345','rtnPrc':'999999999999999.999'}]}
    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear(); app.dependency_overrides.update(self.previous)
    def test_openapi_and_existing_routes(self):
        schema=app.openapi(); paths=schema['paths']
        count=sum(len([m for m in ops if m in ['get','post','put','delete']]) for p,ops in paths.items() if p.startswith(self.base) and not p.startswith(self.base+"/approval") and not p.startswith(self.base+"/status"))
        self.assertEqual(count,7)
        for p,ops in paths.items():
            if p.startswith(self.base):
                for op in ops.values():
                    self.assertTrue(op['security'])
                    self.assertNotIn('chnlCd',[q['name'] for q in op.get('parameters',[])])
        self.assertIn('/sal/clt/bil/insert',paths)
    def test_all_reads_mapping_and_empty_lists(self):
        for suffix in ['/igs/list','/reg/list','/master/list','/detail/QC261021-0001']:
            with self.subTest(suffix=suffix):
                self.db.rows=[]
                response=self.client.get(self.base+suffix,params={'fmDt':'2026-10-01','toDt':'2026-10-21','orgInsrlNo':'O261020-0001','orgInsrlSeq':1})
                self.assertEqual(response.status_code,200,response.text); self.assertEqual(response.json(),[])
                self.assertEqual(self.db.calls[-1][1]['chnl_cd'],self.user['chnlCd'])
                self.db.rows=[{'RTN_QTY':Decimal('1.12345'),'RTN_NO':'QC261021-0001','RTN_AVAIL_QTY':Decimal('3.12345')}]
                response=self.client.get(self.base+suffix,params={'fmDt':'2026-10-01','toDt':'2026-10-21','orgInsrlNo':'O261020-0001','orgInsrlSeq':1})
                self.assertEqual(response.json()[0]['rtnQty'],'1.12345')
        self.assertIn('@SEARCH = NULL',self.db.calls[2][0])
        self.assertEqual(self.db.commits,0)
    def test_igs_item_name_size_and_quantities(self):
        self.db.rows=[{'ITM_CD':'PRD-PRS-001','ITM_NM':'프론트 브라켓 LH','ITM_SZ_NM':'1.6T × 120 × 180','OUT_QTY':Decimal('10'),'RTN_QTY':Decimal('2'),'RTN_AVAIL_QTY':Decimal('8')}]
        r=self.client.get(self.base+'/igs/list',params={'fmDt':'2026-10-01','toDt':'2026-10-21'})
        self.assertEqual(r.status_code,200,r.text)
        row=r.json()[0]
        self.assertEqual((row['itmCd'],row['itmNm'],row['itmSzNm']),('PRD-PRS-001','프론트 브라켓 LH','1.6T × 120 × 180'))
        self.assertEqual((row['outQty'],row['rtnQty'],row['rtnAvailQty']),('10','2','8'))
        props=app.openapi()['components']['schemas']['SalRtnIgsListItem']['properties']
        self.assertIn('itmNm',props); self.assertIn('itmSzNm',props)
    def test_reg_requires_selected_shipment_pair(self):
        for query in [{},{'orgInsrlNo':'O261020-0001'},{'orgInsrlSeq':1},{'orgInsrlNo':'','orgInsrlSeq':1},{'orgInsrlNo':'   ','orgInsrlSeq':1},{'orgInsrlNo':'O261020-0001','orgInsrlSeq':0},{'orgInsrlNo':'O261020-0001','orgInsrlSeq':100000},{'orgInsrlNo':'O261020-0001','orgInsrlSeq':'1.5'}]:
            with self.subTest(query=query):
                self.assertEqual(self.client.get(self.base+'/reg/list',params=query).status_code,422)
        self.assertEqual(self.db.calls,[])
        op=app.openapi()['paths'][self.base+'/reg/list']['get']
        query={p['name']:p for p in op['parameters']}
        self.assertTrue(query['orgInsrlNo']['required']); self.assertTrue(query['orgInsrlSeq']['required'])
    def test_reg_pair_mapping_without_date_or_status_filter(self):
        self.db.rows=[{'RTN_NO':'QC-1','RTN_ST':'R','RTN_DT':'2026-09-01'}, {'RTN_NO':'QC-2','RTN_ST':'A','RTN_DT':'2026-10-01'}, {'RTN_NO':'QC-3','RTN_ST':'C','RTN_DT':'2026-10-21'}]
        r=self.client.get(self.base+'/reg/list',params={'orgInsrlNo':'O261020-0001','orgInsrlSeq':1,'chnlCd':'spoof'})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual([v['rtnSt'] for v in r.json()],['R','A','C'])
        sql,p=self.db.calls[0]
        self.assertIn('@ORG_INSRL_NO = :org_insrl_no',sql); self.assertIn('@ORG_INSRL_SEQ = :org_insrl_seq',sql)
        self.assertEqual(p,{'chnl_cd':'C250915-SY','org_insrl_no':'O261020-0001','org_insrl_seq':1,'fm_dt':None,'to_dt':None,'co_no':None,'area_cd':None,'rtn_st':None})
        self.db.rows=[]
        self.assertEqual(self.client.get(self.base+'/reg/list',params={'orgInsrlNo':'O261020-0001','orgInsrlSeq':2}).json(),[])
    def test_reg_existing_optional_filters_preserved(self):
        r=self.client.get(self.base+'/reg/list',params={'orgInsrlNo':'O261020-0001','orgInsrlSeq':1,'fmDt':'2026-10-01','toDt':'2026-10-21','coNo':'PRS-C001','areaCd':'100','rtnSt':'C'})
        self.assertEqual(r.status_code,200,r.text)
        p=self.db.calls[0][1]
        self.assertEqual((p['fm_dt'],p['to_dt'],p['co_no'],p['area_cd'],p['rtn_st']),('2026-10-01','2026-10-21','PRS-C001','100','C'))
    def test_insert_multiple_results_and_exact_json(self):
        self.payload['details'].append({**self.payload['details'][0],'orgInsrlSeq':2})
        self.db.cur.rows.append(('OK','QC261021-0001',2,'R',Decimal('2.00001')))
        r=self.client.post(self.base,json=self.payload)
        self.assertEqual(r.status_code,200,r.text); self.assertEqual(len(r.json()),2)
        sql,p=self.db.cur.calls[0]
        self.assertIn('SP_SAL_RTN_INSERT',sql); self.assertEqual(p[0],self.user['chnlCd']); self.assertEqual(p[-2:],('SY','SY'))
        self.assertEqual(json.loads(p[6])[0]['rtnPrc'],'999999999999999.999')
        self.assertEqual(self.db.commits,1); self.assertTrue(self.db.cur.closed)
    def test_update_null_empty_zero_preserved(self):
        r=self.client.put(self.item,json={'rtnQty':'1.12345','rtnRsn':'','rtnPrc':0})
        self.assertEqual(r.status_code,200,r.text)
        sql,p=self.db.cur.calls[0]; self.assertIn('SP_SAL_RTN_UPDATE',sql)
        self.assertEqual(p,('C250915-SY','QC261021-0001',1,Decimal('1.12345'),Decimal('0'),None,None,'',None,None,'SY'))
    def test_cancel_body_and_omitted_body(self):
        for body in [None,{'cancelRsn':'고객 요청'}]:
            self.db=FakeDb(); self.db.cur.rows=[('OK','QC261021-0001',1,'C',Decimal('1'))]
            kwargs={} if body is None else {'json':body}
            r=self.client.request('DELETE',self.item,**kwargs)
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(self.db.cur.calls[0][1],('C250915-SY','QC261021-0001',1,None if body is None else '고객 요청','SY'))
    def test_invalid_inputs_do_not_write(self):
        for qty in [0,-1,'1.123456','NaN','Infinity','10000000000000']:
            p=deepcopy(self.payload); p['details'][0]['rtnQty']=qty
            self.assertEqual(self.client.post(self.base,json=p).status_code,422)
        for field in ['rtnDt','coNo','areaCd','details']:
            p=deepcopy(self.payload); del p[field]
            self.assertEqual(self.client.post(self.base,json=p).status_code,422)
        for field in ['chnlCd','creUsrId','rtnNo']:
            self.assertEqual(self.client.post(self.base,json={**self.payload,field:'spoof'}).status_code,422)
        self.assertEqual(self.client.put(self.item,json={}).status_code,422)
        self.assertEqual(self.client.post(self.base,json={**self.payload,'details':[]}).status_code,422)
        self.assertEqual(self.db.cur.calls,[])
    def test_invalid_query_and_path(self):
        for params in [{},{'fmDt':'2026-10-22','toDt':'2026-10-21'},{'fmDt':'bad','toDt':'2026-10-21'},{'fmDt':'2026-10-21','toDt':'9999-12-31'}]:
            self.assertEqual(self.client.get(self.base+'/igs/list',params=params).status_code,422)
        self.assertEqual(self.client.get(self.base+'/reg/list',params={'rtnSt':'Y'}).status_code,422)
        self.assertEqual(self.client.put(self.base+'/QC/0',json={'rtnQty':1}).status_code,422)
        self.assertEqual(self.db.calls,[])
    def test_authentication(self):
        self.user={}
        self.assertEqual(self.client.post(self.base,json=self.payload).status_code,401)
        self.assertEqual(self.client.get(self.base+'/reg/list',params={'orgInsrlNo':'O261020-0001','orgInsrlSeq':1}).status_code,401)
        del app.dependency_overrides[get_current_user]
        self.assertIn(self.client.get(self.base+'/reg/list',params={'orgInsrlNo':'O261020-0001','orgInsrlSeq':1}).status_code,(401,403))
    def test_business_error_and_system_error_rollback(self):
        for method,payload in [('POST',self.payload),('PUT',{'rtnQty':1}),('DELETE',{'cancelRsn':'취소'})]:
            for error,code in [(pyodbc.Error('42000','[SQL Server]Only pending return details can be updated. (53510)'),400),(pyodbc.Error('08001','server=private'),500)]:
                self.db=FakeDb(); self.db.cur.error=error
                r=self.client.request(method,self.base if method=='POST' else self.item,json=payload)
                self.assertEqual(r.status_code,code,r.text); self.assertIn('detail',r.json()); self.assertNotIn('private',r.text)
                self.assertEqual((self.db.commits,self.db.rollbacks),(0,1)); self.assertTrue(self.db.cur.closed)
    def test_invalid_result_and_deferred_errors(self):
        for rows in [[],[('ERR','QC',1,'R',1)],[('OK',None,1,'R',1)]]:
            self.db=FakeDb(); self.db.cur.rows=rows
            self.assertEqual(self.client.post(self.base,json=self.payload).status_code,500)
            self.assertEqual((self.db.commits,self.db.rollbacks),(0,1))
        self.db=FakeDb(); self.db.cur.deferred_error=pyodbc.Error('08001','private')
        self.assertEqual(self.client.post(self.base,json=self.payload).status_code,500)
        self.assertEqual((self.db.commits,self.db.rollbacks),(0,1))
    def test_rowcount_messages(self):
        self.db.cur.description=None
        self.assertEqual(self.client.post(self.base,json=self.payload).status_code,200)


if __name__=='__main__': unittest.main()
