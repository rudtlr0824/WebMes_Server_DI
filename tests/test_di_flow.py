"""인메모리 시험 전용. 실제 환경 설정 및 DB 연결을 불러오지 않는다."""
from datetime import timedelta
from decimal import Decimal
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.di.api import make_router
from app.di.schema import audit, ddl
from app.di.views import PAGES, View
from app.di.service import Store, now, FORMS
from di_scenario import CHANNEL, setup, seed, create


@pytest.fixture(scope="module")
def fixture_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    setup(engine)
    seed(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def s(fixture_db):
    with fixture_db.connect() as conn:
        conn.exec_driver_sql("BEGIN")
        with Session(conn, join_transaction_mode="create_savepoint") as session:
            yield Store(session, CHANNEL, "DEMO")
        conn.rollback()


def find(s, key, **criteria):
    return next(r for r in s.all(key) if all(r[k] == v for k, v in criteria.items()))


def update(s, key, old, **values):
    fields = {f.key: old[f.key] for f in FORMS[key].fields}
    return s.change(key, "update", fields | values, old["id"], old["version"])


def day(n):
    return now().date() + timedelta(days=n)


def test_all_views(fixture_db):
    app = FastAPI()
    def session():
        with Session(fixture_db) as db:
            yield db
    app.include_router(make_router(session, lambda: {"usrId": "DEMO", "chnlCd": CHANNEL}))
    with TestClient(app) as client:
        for page, keys in PAGES.items():
            for key in keys.split():
                response = client.get(f"/di/{page}?sheet={key}")
                assert response.status_code == 200, (page, key, response.text)
                data = response.json()["data"]
                assert (data["rows"] or page == "plan") and data["columns"] and data["tabs"]
                assert all(set(r["cells"]) == set(data["columns"]) for r in data["rows"])
                if data["dateLabel"]:
                    period = client.get(f"/di/{page}?sheet={key}&start={day(-61)}&end={day(0)}")
                    assert period.status_code == 200, (page, key, period.text)
                    if key == "utilities":
                        assert any(r["cells"]["설치일"] is None for r in period.json()["data"]["rows"])
        assert client.get("/di/hole?sheet=machines").status_code == 409
        assert client.post("/di/order/orders", json={"action": "create", "values": {"CHNL_CD":"other"}}).status_code == 409


def test_identity_and_conflict(s):
    for channel, user in (("OTHER", "DEMO"), (CHANNEL, "NONE")):
        with pytest.raises(PermissionError):
            Store(s.db, channel, user)
    with pytest.raises(PermissionError):
        Store(s.db, CHANNEL, "VIEW").change("tools", "create", {})
    r = s.all("utilities")[0]
    update(s, "utilities", r, name="새 이름")
    with pytest.raises(ValueError, match="변경"):
        update(s, "utilities", r, name="중복 변경")
    assert s.db.scalar(select(audit).where(audit.c.action == "update"))
    s.change("utilities", "delete", {}, r["id"], 2)
    assert not s.all("utilities")


def test_order_steps(s):
    o = find(s, "orders", lot_no="TEST-104")
    with pytest.raises(ValueError, match="합격"):
        create(s, "shipments", lot=o["id"], delivery="S-1", day=day(0), qty=10)
    with pytest.raises(ValueError, match="불량"):
        create(s, "finals", lot=o["id"], owner="test", result="합격", day=day(0), qty=o["qty"], defect=1, reason="파손")
    with pytest.raises(ValueError, match="생산 완료"):
        create(s, "finals", lot=o["id"], owner="test", result="합격", day=day(0), qty=o["qty"])
    create(s, "runs", lot=o["id"], machine=find(s, "machines", code="T-C01")["id"], day=day(0),
           start_time="08:00", end_time="09:00", qty=200, owner="A")
    create(s, "finals", lot=o["id"], owner="test", result="합격", day=day(0), qty=o["qty"])
    create(s, "shipments", lot=o["id"], delivery="S-1", day=day(0), qty=10)
    with pytest.raises(ValueError, match="출하량"):
        create(s, "shipments", lot=o["id"], delivery="S-2", day=day(0), qty=o["qty"])
    create(s, "shipments", lot=o["id"], delivery="S-2", day=day(0), qty=o["qty"]-10)
    assert not View(s, search="TEST-104").build("wip", "wip")["rows"]
    assert View(s, day(0), day(0)).build("lead", "lead")["metrics"][0]["value"] == 2


def test_price_history(s):
    rate = find(s, "rates", process="CNC")
    old = find(s, "completions", process="CNC")
    with pytest.raises(ValueError, match="겹칩니다"):
        create(s, "rates", product=rate["product"], start=day(-1), rate="1.234")
    update(s, "rates", rate, rate="0.55")
    update(s, "completions", old, memo="설명만 변경")
    assert s.get("completions", old["id"])["applied_rate"] == Decimal("0.18")
    o = find(s, "orders", lot_no="TEST-104")
    create(s, "rates", product=o["product"], tool=o["tool"], start=day(-1), rate="0.7")
    with pytest.raises(ValueError, match="양품"):
        create(s, "completions", lot=o["id"], day=day(0), qty=3)
    create(s, "runs", lot=o["id"], machine=find(s, "machines", code="T-C01")["id"], day=day(0),
           start_time="08:00", end_time="09:00", qty=3, owner="A")
    create(s, "completions", lot=o["id"], day=day(0), qty=3)
    daily = View(s, day(0), day(0)).build("daily", "sales")
    assert daily["metrics"][-1]["value"] == Decimal("2520")
    with pytest.raises(ValueError, match="초과"):
        create(s, "completions", lot=o["id"], day=day(0), qty=o["qty"])


def test_plan_per_machine(s):
    o = find(s, "orders", lot_no="TEST-104")
    old = find(s, "plans", lot=o["id"])
    update(s, "plans", old, qty=80)
    m = find(s, "machines", code="T-C02")["id"]
    create(s, "plans", lot=o["id"], day=day(0), machine=m, qty=120, owner="A")
    with pytest.raises(ValueError, match="초과"):
        create(s, "plans", lot=o["id"], day=day(1), machine=m, qty=1, owner="B")
    create(s, "runs", lot=o["id"], machine=m, day=day(-1), start_time="23:30", end_time="01:00", qty=100, owner="A")
    with pytest.raises(ValueError, match="겹칩니다"):
        create(s, "runs", lot=o["id"], machine=m, day=day(0), start_time="00:55", end_time="01:05", qty=10, owner="A")
    assert View(s, day(0), day(0)).build("uph", "uph")["metrics"][0]["value"] == Decimal("36")


def test_stock(s):
    bit = find(s, "items", code="T-BIT")["id"]
    spare = find(s, "items", code="T-SP")["id"]
    for action, qty in [("사용", 84), ("재입고", 6), ("연마폐기", 6)]:
        with pytest.raises(ValueError, match="부족"):
            create(s, "moves", item=bit, day=day(0), action=action, qty=qty)
    with pytest.raises(ValueError, match="비트"):
        create(s, "moves", item=spare, day=day(0), action="연마출고", qty=1)
    stock = View(s, start=day(-1), search="T-BIT").build("ledger", "ledger")["rows"][0]["cells"]
    assert (stock["기초"], stock["기말"], stock["연마 중"]) == (83, 83, 5)
    assert View(s).build("eq-spare", "spare")["rows"][0]["cells"]["기말"] == 2


def test_purchases(s):
    req = find(s, "requests", decision="대기")
    with pytest.raises(ValueError, match="승인자"):
        s.change("requests", "approve", {}, req["id"], 1)
    with pytest.raises(ValueError, match="승인"):
        create(s, "purchases", request=req["id"], day=day(0), due=day(2), vendor="시험 공급사", code="PO-X")
    Store(s.db, CHANNEL, "LEAD").change("requests", "approve", {}, req["id"], 1)
    po = create(s, "purchases", request=req["id"], day=day(0), due=day(2), vendor="시험 공급사", code="PO-X")
    with pytest.raises(ValueError, match="이미 발주"):
        create(s, "purchases", request=req["id"], day=day(0), due=day(2), vendor="시험 공급사", code="PO-Y")
    with pytest.raises(ValueError, match="수입검사"):
        create(s, "moves", purchase=po, item=req["item"], day=day(0), qty=1)
    create(s, "incoming", purchase=po, qty=10, day=day(0), defect=1, reason="파손", owner="A")
    create(s, "moves", purchase=po, item=req["item"], day=day(0), qty=9)
    with pytest.raises(ValueError, match="수입검사"):
        create(s, "moves", purchase=po, item=req["item"], day=day(0), qty=1)


def test_equipment_and_quality(s):
    assert "반복 비트파손" in View(s).build("eq-alarm", "alerts")["rows"][-1]["cells"]["경보 사유"]
    assert View(s).build("q-bit", "bits")["rows"][0]["cells"]["파손 횟수"] == 3
    assert View(s).build("q-capability", "capability")["rows"][0]["cells"]["Cpk"] > 0
    assert "TB_DI_ORDERS" in ddl() and "DROP " not in ddl() and "ALTER " not in ddl()


def test_bulk_is_atomic(s):
    import csv, io
    from app.di.imports import load_file
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([f.label for f in FORMS["machines"].fields])
    writer.writerow(["MC01", "시험", "UV", "A", "5", "10", "", "", ""])
    first = out.getvalue()
    writer.writerow(["MC02", "시험", "UV", "B", "0", "10", "", "", ""])
    with pytest.raises(ValueError, match="3행"):
        load_file(s, "machines", out.getvalue())
    assert not [r for r in s.all("machines") if r["code"] == "MC01"]
    assert load_file(s, "machines", first) == 1
    assert find(s, "machines", code="MC01")["stage"] == "UV"


def test_series_and_sql(s):
    data = View(s).build("q-capability", "capability")
    assert len(data["series"]) == 2
    cells = data["rows"][0]["cells"]
    assert cells["Cp"] == cells["Cpk"] and cells["Cp"] != cells["Pp"]
    assert data["series"][0]["lcl"] < Decimal("0.25") < data["series"][0]["ucl"]
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / "sql" / "di_extension.sql"
    assert ddl() == path.read_text(encoding="utf-8")
    assert ddl().count("CREATE TABLE") == 36
    assert "TB_DI_RECEIPTS" in ddl() and "TB_DI_ALLOCATIONS" in ddl()


def test_lot_and_process(s):
    o = find(s, "orders", lot_no="TEST-104")
    t = find(s, "tools", tool_no="TOOL-02")
    with pytest.raises(ValueError, match="연결 내역"):
        update(s, "orders", o, tool=t["id"])
    with pytest.raises(ValueError, match="제품의 툴"):
        create(s, "orders", order_no="BAD", product=o["product"], tool=t["id"],
               lot_no="BAD-1", received=day(-1), due=day(0), qty=1, owner="A")
    with pytest.raises(ValueError, match="작업 경로"):
        create(s, "samples", lot=o["id"], machine=find(s,"machines",code="T-L01")["id"],
               day=day(0), clock="12:00", feature="직경", unit="mm", low=0, high=1, value="0.5")
    with pytest.raises(ValueError, match="겹칩니다"):
        create(s, "rates", product=o["product"], start=day(1), rate="0.21")
    with pytest.raises(ValueError, match="연결"):
        s.change("orders", "delete", {}, o["id"], o["version"])


def test_in_line_flow(s):
    o = find(s, "orders", lot_no="TEST-104")
    uid = create(s, "orders", order_no="INLINE", order_line=1, product=o["product"], tool=o["tool"],
                 lot_no="INLINE-1", received=day(-2), due=day(0), qty=12, route="CNC → UV", owner="A")
    create(s, "rates", product=o["product"], process="UV", start=day(-2), rate="0.2")
    for step in ("UV", "CNC"):
        machine = find(s, "machines", stage=step)
        create(s, "plans", lot=uid, machine=machine["id"], day=day(-1), qty=12, owner="A")
        create(s, "runs", lot=uid, machine=machine["id"], day=day(0),
               start_time="03:00" if step == "UV" else "01:00", end_time="04:00" if step == "UV" else "02:00",
               qty=12, owner="A")
        create(s, "completions", lot=uid, process=step, day=day(0), qty=12)
    report = View(s, day(0), day(0)).build("daily", "sales")
    assert {r["cells"]["사업부"] for r in report["rows"]} == {"CNC","레이저"}
    assert View(s, day(0), day(0)).build("uph", "uph")["metrics"][1]["value"] == Decimal("6.48")


def test_good_quantity_and_reversal(s):
    o = find(s, "orders", lot_no="TEST-104")
    m = find(s, "machines", code="T-C01")["id"]
    uid = create(s, "runs", lot=o["id"], machine=m, day=day(-1), start_time="23:30", end_time="00:30",
                 qty=200, defect=1, owner="DEMO")
    for d, n in [(-1, 1), (0, 200)]:
        with pytest.raises(ValueError, match="양품"):
            create(s, "completions", lot=o["id"], day=day(d), qty=n)
    create(s, "completions", lot=o["id"], day=day(0), qty=199)
    with pytest.raises(ValueError, match="양품"):
        s.change("runs", "delete", {}, uid, 1)
    with pytest.raises(ValueError, match="양품"):
        create(s, "finals", lot=o["id"], day=day(0), qty=200, owner="DEMO")
    create(s, "runs", lot=o["id"], machine=m, day=day(0), start_time="00:30", end_time="00:40",
           qty=1, owner="DEMO")
    create(s, "finals", lot=o["id"], day=day(0), qty=200, owner="DEMO")
    with pytest.raises(ValueError, match="합격"):
        create(s, "finals", lot=o["id"], day=day(0), qty=200, result="불합격", owner="DEMO")
    assert View(s, search="TEST-104").build("daily","sales")["metrics"][-1]["value"] == Decimal("42984")


def test_master_integrity_and_filter(s):
    p = find(s, "parts", code="T-P01")
    with pytest.raises(ValueError, match="연결"):
        s.change("parts", "delete", {}, p["id"], p["version"])
    with pytest.raises(ValueError, match="기준정보"):
        create(s, "products", code="T-SP", name="스페어", customer="TEST-02", area=1)
    with pytest.raises(ValueError, match="기준정보"):
        create(s, "products", code="TEST-RAW", name="기판", customer="없는 회사", area=1)
    for page, kind in [("check", "자주검사"), ("work", "작업검사")]:
        assert all(row["cells"]["검사 종류"] == kind for row in View(s).build(page,"checks")["rows"])


def test_inline_tool_atomic(fixture_db):
    app = FastAPI()
    def session():
        with Session(fixture_db) as db:
            yield db
    app.include_router(make_router(session, lambda: {"usrId":"DEMO","chnlCd":CHANNEL}))
    with TestClient(app) as client:
        product = client.get("/di/product").json()["data"]["rows"][0]["id"]
        bad = {"action":"create", "values":{"product":product},
               "newTool":{"tool_no":"ROLLBACK-01","layer":"L1","diameter":"0.2","holes":125}}
        assert client.post("/di/order/orders",json=bad).status_code == 409
        assert client.get("/di/product?sheet=tools&search=ROLLBACK-01").json()["data"]["rows"] == []


def test_reports_with_mixed_lot_references(s):
    lot = find(s,"orders", lot_no="TEST-104")["id"]
    create(s, "signals", machine=find(s,"machines",code="T-C01")["id"], day=day(0), clock="11:00", lot=lot)
    create(s, "moves", item=find(s,"items",code="T-BIT")["id"], day=day(-1), action="사용", qty=1, lot=lot)
    for page,key in [("monitor","signals"),("receive","moves")]:
        report=View(s).build(page,key)
        assert "툴 · 레이어" in report["columns"]
        assert all(set(row["cells"]) == set(report["columns"]) for row in report["rows"])
    create(s, "moves", item=find(s,"items",code="T-BIT")["id"], day=day(0), action="연마폐기", qty=1)
    row = View(s,search="연마폐기").build("dispatch_list","issues")["rows"][0]["cells"]
    assert row["연마 증감"] == -1 and row["가용 잔량"] == 82



def test_contract_and_split_issues():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    setup(engine)
    seed(engine)
    app = FastAPI()

    def session():
        with Session(engine) as db:
            yield db

    app.include_router(make_router(session, lambda: {"usrId": "DEMO", "chnlCd": CHANNEL}))
    with TestClient(app) as c:
        def post(path, body, status=200):
            r = c.post("/di/"+path, json=body)
            assert r.status_code == status, r.text
            return r.json().get("data")

        def read(page="sales-order"):
            return c.get("/di/"+page).json()["data"]

        def current():
            return read()["headers"][0]

        def remaining():
            return [l["remaining"] for l in current()["lines"]]

        product = next(p["value"] for p in read()["products"] if p["parent"] == "TEST-01")
        tool = next(r["id"] for r in read("product?sheet=tools")["rows"] if r["productId"] == product)
        date = day(0).isoformat()
        detail = dict(product=product, qty=100, due=date)
        body = dict(action="create", customer="TEST-01", day=date, due=date, owner="DEMO",
                    lines=[detail, dict(detail, qty=20)])
        save = "sales-order/save"
        post(save, dict(body, lines=[detail, dict(detail, qty=0)]), 409)
        assert not read()["headers"]
        first = post(save, body)
        assert first["code"].startswith("SO-") and remaining() == [100, 20]
        h = current()
        a, b = h["lines"]
        common = dict(route="CNC", owner="DEMO", tool=tool)
        order = dict(common, line_id=a["id"], header_version=h["version"], qty=60)
        issue = "order/orders"
        one = post(issue, dict(action="create", values=order))["id"]
        assert remaining() == [40, 20]
        status = [r["cells"] for r in read("order_list")["rows"] if r["cells"]["수주번호"] == first["code"]]
        assert {row["순번"]:row["상세 미지시 잔량"] for row in status} == {1:40, 2:20}
        post(issue, dict(action="create", values=order), 409)
        post(issue, dict(action="create", values=dict(order, qty=40)))
        assert remaining() == [0, 20]
        post(issue, dict(action="update", id=one, version=1, values=dict(order, qty=45)))
        assert remaining() == [15, 20]
        edit = dict(body, id=h["id"], version=h["version"], action="update", lines=[a, b])
        post(save, dict(edit, lines=[dict(a, qty=84), b]), 409)
        post(save, dict(edit, lines=[b]), 409)
        post(save, dict(edit, action="delete"), 409)
        post(save, dict(edit, lines=[dict(a, qty=90), b]))
        assert remaining() == [5, 20]
        post(save, edit, 409)
        post(issue, dict(action="create", values=dict(order, qty=1)), 409)
        post("plan/orders", dict(action="delete", id=one, version=2), 409)
        post(issue, dict(action="delete", id=one, version=2))
        assert remaining() == [50, 20]
        plan = post("plan/orders", dict(action="create", values=dict(common, qty=7, product=product,
                    received=date, due=date, order_no="FAKE")))["id"]
        assert remaining() == [50, 20]
        assert read("plan")["rows"][0]["values"]["order_no"] == ""
        assert not any(r["id"] == plan for r in read("order")["rows"])
        machine = next(x["id"] for x in read("equipment")["rows"] if x["values"]["code"] == "T-C02")
        work = next(x["id"] for x in read("order")["rows"] if x["values"]["order_no"] == first["code"])
        for idx, (lot,qty) in enumerate([(plan, 7), (work, 40)]):
            run = dict(lot=lot, qty=qty, defect=0, machine=machine, day=date, owner="DEMO",
                       start_time=f"0{idx}:00", end_time=f"0{idx}:25")
            post("run/runs", dict(action="create", values=dict(run, qty=qty+1)), 409)
            post("run/runs", dict(action="create", values=run))
        post(issue, dict(action="delete", id=work, version=1), 409)
        assert remaining() == [50, 20]
    engine.dispose()
