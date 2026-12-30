"""대일 수금 및 월말 잔액 회귀 시험. SQLite 메모리에서만 실행한다."""
from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.di.api import make_router
from app.di.service import Store
from di_scenario import CHANNEL, setup, seed, create


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread":False}, poolclass=StaticPool)
    setup(engine)
    seed(engine)
    with Session(engine) as db:
        s = Store(db, CHANNEL, "DEMO")
        for o in s.all("orders"):
            p = s.get("products", o["product"])
            create(s, "sales_headers", code=o["order_no"], owner="DEMO", day=o["received"],
                   due=o["due"], customer=p["customer"])
        c = next(x for x in s.all("completions") if s.get("orders",x["lot"])["order_no"]=="SO-101")
    def session():
        with Session(engine) as db:
            yield db
    app = FastAPI()
    app.include_router(make_router(session, lambda: {"usrId":"DEMO","chnlCd":CHANNEL}))
    with TestClient(app,base_url="http://testserver/di/collections/") as web:
        yield web, c
    engine.dispose()


def test_payment(client):
    web,c = client
    d = c["day"]
    body = dict(cltCoCd="TEST-01",cltBilDt=str(d),details=[dict(slRlseNo="SO-101",cltAmt=4000)])
    assert web.post("bil/insert", json=body|dict(cltBilDt=str(d-timedelta(days=1)))).status_code==409
    assert web.post("bil/insert", json=body|dict(cltCoCd="TEST-02")).status_code==409
    assert web.post("bil/insert", json=body|dict(details=body["details"]*2)).status_code==409
    code = web.post("bil/insert",json=body).json()["cltBilNo"]
    detail = web.get("bil/detail/"+code).json()
    assert Decimal(detail["details"][0]["rmnAmt"]) == 30240-4000
    assert web.post("bil/insert",json=body|dict(details=[dict(slRlseNo="SO-101",cltAmt=26241)])).status_code==409
    ym = str(d)[:7]
    history = web.get("status/history/SO-101?ym="+ym).json()["items"]
    assert len(history)==1 and history[0]["cltBilNo"]==code
    params = {"ym":ym,"coNo":"TEST-01"}
    assert Decimal(web.get("status/summary",params=params).json()["totalCltAmt"])==4000
    orders = web.get("status/list",params=params).json()["items"]
    assert next(r for r in orders if r["slRlseNo"]=="SO-101")["cltSt"]=="P"
    following = str(d.replace(day=28)+timedelta(days=5))[:7]
    order = next(r for r in web.get("status/list?ym="+following).json()["items"] if r["slRlseNo"]=="SO-101")
    assert Decimal(order["prevRmnAmt"])==26240
    update = body|dict(version=1,cltBilNo=code,cltDcRt="5")
    assert web.put("bil/update",json=update).status_code==200
    assert web.put("bil/update",json=update).status_code==409
    assert Decimal(web.get("bil/detail/"+code).json()["details"][0]["rmnAmt"])==26040
    assert web.request("DELETE","bil/delete",json={"version":2,"cltBilNo":code}).status_code==200
    assert not web.get("status/history/SO-101?ym="+ym).json()["items"]


def test_complete_payment_and_reversal_guard(client):
    web,c = client
    body = dict(cltCoCd="TEST-01",cltBilDt=str(c["day"]),details=[dict(slRlseNo="SO-101",cltAmt=30240)])
    assert web.post("bil/insert",json=body).status_code==200
    url = "http://testserver/di/run/completions"
    assert web.post(url,json={"action":"delete","id":c["id"],"version":c["version"]}).status_code==409
    assert web.post("bil/insert",json=body).status_code==409
    items = web.get("bil/mst/list?fmDt=2000-01-01&toDt=2099-01-01").json()["items"]
    assert next(r for r in items if r["slRlseNo"]=="SO-101")["cltSt"]=="수금완료"
