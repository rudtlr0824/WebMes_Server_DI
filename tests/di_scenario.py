"""격리된 시험 DB 전용. 가상 품번, 설비, 고객사와 상대 일자를 사용한다."""
from datetime import timedelta
from sqlalchemy.orm import Session
from app.di.schema import access, metadata
from app.di.service import Store, now
from app.di.catalog import FORMS

CHANNEL = "C260701-DI"


def setup(engine):
    assert engine.dialect.name == "sqlite"
    metadata.create_all(engine)
    with Session(engine) as db:
        if db.scalar(access.select().limit(1)):
            return
        db.execute(access.insert(), [
            {"CHNL_CD": CHANNEL, "usr_id": "DEMO", "role": "admin"},
            {"CHNL_CD": CHANNEL, "usr_id": "LEAD", "role": "write"},
            {"CHNL_CD": CHANNEL, "usr_id": "VIEW", "role": "read"}])
        db.commit()


def create(store, key, **values):
    data = {f.key: f.default for f in FORMS[key].fields if f.default}
    return store.change(key, "create", data | values)


def master_data(s):
    # 이 함수는 격리한 SQLite 시험판에서만 호출한다. 최초 실행 시 이전에 등록된 자료도 보존한다.
    if not s.all("parts"):
        parts = {r["code"]: (r["name"], r["spec"], r.get("unit", "장"), kind)
                 for src, kind in [("items", "자재"), ("products", "제품")] for r in s.all(src)}
        for code, name, spec, unit, kind in [
            ("T-P01", "시험 기판 B1", "600 × 900", "장", "제품"),
            ("T-P02", "시험 기판 B2", "600 × 900", "장", "제품"),
            ("TEST-RAW", "예제 품목", "600 × 900", "장", "공용"),
            ("T-BIT", "드릴 비트", None, "개", "자재"), ("T-SP", "스핀들 부속", None, "개", "자재"),
            ("T-BD", "고객사 원판", None, "장", "자재")]:
            parts.setdefault(code, (name, spec, unit, kind))
        for code, (name, spec, unit, kind) in parts.items():
            create(s, "parts", code=code, name=name, spec=spec, unit=unit, kind=kind)
    if not s.all("partners"):
        partners = {"TEST-01": ("시험 고객사 1", "고객사"), "TEST-02": ("시험 고객사 2", "고객사"),
                    "시험 공급사": ("시험 공급사", "공급사")}
        for r in s.all("products"):
            partners.setdefault(r["customer"], (r["customer"], "고객사"))
        for r in s.all("purchases"):
            partners.setdefault(r["vendor"], (r["vendor"], "공급사"))
        for code, (name, kind) in partners.items():
            create(s, "partners", code=code, name=name, kind=kind)


def seed(engine):
    assert engine.dialect.name == "sqlite"
    with Session(engine) as db:
        s = Store(db, CHANNEL, "DEMO")
        master_data(s)
        if s.all("machines"):
            return
        def add(key, **values):
            return create(s, key, **values)
        def day(offset):
            return (now().date()+timedelta(days=offset)).isoformat()
        worker = "시험 담당"
        cnc = add("machines", code="T-C01", name="CNC 1호", stage="CNC", line="A",
                  threshold=3, window=60, temp=45, vibration=8)
        laser = add("machines", code="T-L01", name="레이저 1호", stage="UV", line="B", threshold=3, window=60)
        add("machines", code="T-C02", name="CNC 2호", stage="CNC", line="A", threshold=3, window=60)
        add("utilities", code="T-U01", name="공기압축기", plant="시험동", capacity="15 kW", qty=1, owner=worker)
        for i, (machine, step, series) in enumerate([(cnc, "CNC", "B1"), (laser, "UV", "B2")]):
            p = add("products", code=f"T-P0{i+1}", name=f"시험 기판 {series}", customer=f"TEST-0{i+1}",
                    series=series, area="0.54", spec="600 × 900")
            t = add("tools", product=p, tool_no=f"TOOL-0{i+1}", layer="L1-L4", diameter="0.25", holes=1200+i*500)
            add("capacity", product=p, machine=machine, speed=220)
            add("pcb", product=p, stage=step, sequence=1, spec="툴 번호 및 레이어 확인")
            add("rates", product=p, process=step, start=day(-180), rate="0.18" if not i else "0.25")
            for j in range(4):
                d = [-65, -35, -5, -1][j]
                n = 140+j*20
                lot = add("orders", lot_no=f"TEST-{i+1}0{j+1}", order_no=f"SO-{i+1}0{j+1}",
                          product=p, tool=t, received=day(d-1), due=day(d+1), qty=n, route=step, owner=worker)
                add("plans", lot=lot, day=day(d), machine=machine, qty=n, owner=worker)
                if j == 3:
                    continue
                add("runs", lot=lot, machine=machine, day=day(d), start_time="08:00", end_time="09:00",
                    qty=n, owner=worker)
                add("completions", lot=lot, process=step, day=day(d), qty=n)
                add("checks", lot=lot, stage=step, day=day(d), qty=n, owner=worker, kind="자주검사" if not i else "작업검사")
                add("finals", lot=lot, day=day(d), qty=n, owner=worker)
                add("shipments", lot=lot, delivery=f"OUT-{i+1}0{j+1}", day=day(d+(2 if j==1 else 0)), qty=n)
                add("complaints", lot=lot, day=day(d+2), qty=1, cost=1200, issue="시료 확인 요청", owner=worker)
                for k in range(4):
                    add("samples", lot=lot, machine=machine, day=day(d), clock=f"08:1{k}", feature="홀 직경",
                        unit="mm", low="0.20", high="0.30", value=["0.24","0.25","0.26","0.25"][k])
        add("signals", machine=laser, day=day(-1), clock="10:00", event="가동")
        for i in range(3):
            add("signals", machine=cnc, day=day(-1), clock=f"10:0{i}", event="비트파손",
                temp=42+i*2, vibration=5, door="닫힘")
        pm = add("pm", machine=cnc, task="스핀들 점검", cycle=30, day=day(-7), owner=worker)
        add("maintenance", pm=pm, day=day(-7), owner=worker, action="진동 및 체결 상태 확인")
        add("tf", machine=cnc, task="비트 파손 원인 검토", day=day(-1), due=day(7), owner=worker)
        add("gauges", code="T-G01", name="측정기", cert="TEST-CERT", day=day(-60), cycle=90, owner=worker)
        bit = add("items", code="T-BIT", name="드릴 비트", kind="비트", unit="개", price=1000, minimum=30)
        spare = add("items", code="T-SP", name="스핀들 부속", kind="스페어", unit="개", price=3000, minimum=3)
        sheet = add("items", code="T-BD", name="고객사 원판", kind="원판사급", unit="장", price=0)
        add("rules", minimum=0, approver="LEAD")
        for index in range(2):
            request = add("requests", code=f"REQ-0{index+1}", day=day(-8), item=bit, qty=100, price=1000,
                          team="시험 생산팀", due=day(-3))
            if index:
                break
            Store(db, CHANNEL, "LEAD").change("requests", "approve", {}, request, 1)
            po = add("purchases", code="PO-01", request=request, day=day(-7), vendor="시험 공급사", due=day(-3))
            add("incoming", purchase=po, day=day(-6), qty=100, owner=worker)
            add("moves", day=day(-6), item=bit, qty=100, purchase=po)
        for i, action in enumerate(["연마출고", "재입고", "사용", "폐기"]):
            add("moves", day=day(-5+i), item=bit, action=action, qty=[20, 15, 10, 2][i])
        add("moves", day=day(-5), item=spare, qty=3)
        add("replacement", machine=cnc, day=day(-2), item=spare, qty=1, reason="정기 교체", owner=worker)
        add("moves", day=day(-5), item=sheet, qty=10, customer="TEST-01")
        add("moves", day=day(-4), item=sheet, qty=2, customer="TEST-01", action="사용", deduct=1000)
