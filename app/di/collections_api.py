"""수주별 작업완료 매출(공급가)과 수금. 기존 영업 전표와 분리한다."""
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import json
from uuid import uuid4

from fastapi import Depends
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select, func

from .schema import receipts, allocations, audit
from .service import require, now

ZERO = Decimal(0)


class Allocation(BaseModel):
    slRlseNo: str
    cltAmt: Decimal = Field(gt=0, max_digits=15, decimal_places=3)
    cltRmk: str | None = Field(None, max_length=500)


class Bill(BaseModel):
    model_config = ConfigDict(str_max_length=500)
    cltBilDt: date
    cltCoCd: str | None = None
    cltBilNo: str | None = None
    version: int | None = None
    cltCd: str | None = None
    cltBilCd: str | None = None
    bankAcctCd: str | None = None
    bankAcctNm: str | None = None
    cltUsrNm: str | None = None
    bilRmk: str | None = None
    cltDcRt: Decimal = Field(default=ZERO, ge=0, le=100, decimal_places=3)
    lossFlg: str = "N"
    details: list[Allocation] = Field(min_length=1, max_length=500)


class Cancel(BaseModel):
    cltBilNo: str
    version: int


def ledger(s):
    sales = defaultdict(list)
    for c in s.all("completions"):
        order = s.get("orders", c["lot"])
        if order["order_no"]:
            sales[order["order_no"]].append((c["day"], c["qty"] * c["holes"] * c["applied_rate"]))
    docs = {}
    for r in s.db.execute(select(receipts).where(receipts.c.CHNL_CD == s.channel)).mappings():
        docs[r.number] = dict(**json.loads(r.attributes), cltBilNo=r.number, areaCd="DI",
                              coNo=r.customer, cltBilDt=r.day, version=r.version, details=[])
    paid = defaultdict(list)
    for r in s.db.execute(select(allocations).where(allocations.c.CHNL_CD == s.channel)).mappings():
        b = docs[r.number]
        h = s.get("sales_headers", r.header)
        line = dict(slRlseNo=h["code"], slRlseDt=h["day"], cltAmt=str(r.paid),
                    cltDcAmt=str(r.discount), settleAmt=str(r.paid+r.discount), cltRmk=r.remark)
        b["details"].append(line)
        paid[h["code"]].append((b["cltBilDt"], r.paid, r.discount, b, line))
    return sales, paid, docs


def validate_balances(s):
    sales, paid, _ = ledger(s)
    for code, rows in paid.items():
        events = defaultdict(Decimal)
        for day, amount in sales[code]:
            events[day] += amount
        for day, cash, dc, *_ in rows:
            events[day] -= cash + dc
        balance = ZERO
        for day in sorted(events):
            balance += events[day]
            require(balance >= 0, f"{code} · {day} 기준 수금액과 할인이 작업완료 매출을 초과합니다.")


def write_bill(s, payload, action):
    if s.role not in ("write", "admin"):
        raise PermissionError("수금 변경 권한이 없습니다.")
    s.lock()
    code = payload.cltBilNo
    old = None
    current = None
    if action == "create":
        require(not code, "수금번호는 자동 부여됩니다.")
        seq = s.db.scalar(select(func.count()).select_from(audit).where(
            audit.c.CHNL_CD == s.channel, audit.c.entity == "receipts", audit.c.action == "create"))
        code = f"RC-{now():%Y%m%d}-{seq+1:05d}"
    else:
        old = ledger(s)[2].get(code)
        require(old and old["version"] == payload.version, "수금 내역이 변경되었습니다. 다시 조회하세요.")
        s.db.execute(allocations.delete().where(allocations.c.CHNL_CD == s.channel, allocations.c.number == code))
    where = (receipts.c.CHNL_CD == s.channel) & (receipts.c.number == code)
    if action == "delete":
        s.db.execute(receipts.delete().where(where))
    else:
        co = old["coNo"] if old else payload.cltCoCd
        headers = {h["code"]: h for h in s.all("sales_headers") if h["customer"] == co}
        require(len(set(x.slRlseNo for x in payload.details)) == len(payload.details), "수주 중복입니다.")
        require(payload.lossFlg == "N", "차손 처리는 별도 정산 대상입니다.")
        attributes = payload.model_dump(mode="json", exclude={"details", "cltBilNo", "version", "cltCoCd", "cltBilDt"})
        values = dict(day=payload.cltBilDt, customer=co, version=old["version"] + 1 if old else 1,
                      attributes=json.dumps(attributes, ensure_ascii=False))
        rows = []
        for line in payload.details:
            require(line.slRlseNo in headers, "같은 고객사의 대일전자 수주만 선택하세요.")
            discount = (line.cltAmt * payload.cltDcRt / 100).quantize(Decimal(".001"), rounding=ROUND_HALF_UP)
            rows.append(dict(CHNL_CD=s.channel, number=code, header=headers[line.slRlseNo]["id"],
                             paid=line.cltAmt, discount=discount, remark=line.cltRmk))
        stmt = receipts.update().where(where) if old else receipts.insert().values(CHNL_CD=s.channel, number=code)
        s.db.execute(stmt.values(**values))
        s.db.execute(allocations.insert(), rows)
        validate_balances(s)
        current = ledger(s)[2][code]
    s.db.execute(audit.insert().values(CHNL_CD=s.channel, id=str(uuid4()), record_id=code,
        entity="receipts", actor=s.user, action=action, changed_at=now(),
        previous=json.dumps(old, default=str, ensure_ascii=False) if old else None,
        current_value=json.dumps(current, default=str, ensure_ascii=False) if current else None))
    s.db.commit()
    return {"rtnCd":"OK", "cltBilNo":code}


def month(ym):
    first = date.fromisoformat(ym + "-01")
    require(1 <= first.year <= 9998, "조회 월을 확인하세요.")
    return first, date(first.year + (first.month == 12), first.month % 12 + 1, 1)


def report(s, ym=None, customer=None):
    first, until = month(ym) if ym else (date.min, date.max)
    names = {o["value"]: o["name"] for o in s.options("고객사")}
    sales, payments, docs = ledger(s)
    orders, history = [], []
    totals = defaultdict(lambda: [ZERO]*5)
    for h in sorted(s.all("sales_headers"), key=lambda x:x["code"], reverse=True):
        co, code = h["customer"], h["code"]
        if customer and co != customer or h["day"] >= until:
            continue
        name = names.get(co) or co
        sold = sum((v for d,v in sales[code] if d < until), ZERO)
        before = sum((v for d,v in sales[code] if d < first), ZERO)
        rows = [p for p in payments[code] if p[0] < until]
        collected = sum((p[1] for p in rows), ZERO)
        dc = sum((p[2] for p in rows), ZERO)
        prev_cash = sum((p[1] for p in rows if p[0] < first), ZERO)
        prev_dc = sum((p[2] for p in rows if p[0] < first), ZERO)
        opening = before-prev_cash-prev_dc
        balance = sold-collected-dc
        state = "금액없음" if not sold else "수금완료" if not balance else "부분수금" if rows else "미수"
        dims = dict(prevRmnAmt=str(opening), curSaleAmt=str(sold-before), curCltAmt=str(collected-prev_cash),
                    curDcAmt=str(dc-prev_dc), rmnAmt=str(balance))
        if sold and any(Decimal(v) for v in dims.values()):
            for i,v in enumerate(dims.values()):
                totals[co][i] += Decimal(v)
        if not ym or sold and any(Decimal(v) for v in dims.values()):
            orders.append(dict(**dims, rn=len(orders)+1, slRlseNo=code, slRlseDt=h["day"], coNo=co, coNm=name,
                slAmt=str(sold), cltAmt=str(collected), cltDcAmt=str(dc), cltStNm=state,
                cltSt={"수금완료":"C", "부분수금":"P"}.get(state, "N") if ym else state,
                lastCltDt=max((r[0] for r in rows), default=None), cltCnt=len(rows)))
        for day, amount, discount, b, item in rows:
            history.append({**{k:v for k,v in b.items() if k != "details"}, **item, "coNm":name})
            item.update(slAmt=str(sold), totalCltAmt=str(collected), rmnAmt=str(balance),
                        maxEditAmt=str(balance+amount+discount))
    customers = [dict(rn=i,coNo=co,coNm=names.get(co) or co,prevRmnAmt=str(a),curSaleAmt=str(b),
                     curCltAmt=str(c),curDcAmt=str(d),rmnAmt=str(e))
                 for i,(co,(a,b,c,d,e)) in enumerate(sorted(totals.items()),1)]
    summary = dict(zip(("totalPrevRmnAmt","totalSaleAmt","totalCltAmt","totalDcAmt","totalRmnAmt"),
                       (str(sum((v[i] for v in totals.values()),ZERO)) for i in range(5))))
    for b in docs.values():
        b.update(coNm=names.get(b["coNo"]) or b["coNo"],
                 cltAmt=str(sum(Decimal(r["cltAmt"]) for r in b["details"])))
    return orders, customers, dict(**summary, coCnt=len(customers)), history, docs


def attach(router, service):
    path = "/collections"

    @router.get(path + "/customers")
    def choices(s=Depends(service)):
        return [dict(coNo=o["value"], coNm=o["name"]) for o in s.options("고객사")]

    @router.get(path + "/bil/mst/list")
    def orders(fmDt: date, toDt: date, coNo: str = "", s=Depends(service)):
        return {"items":[o for o in report(s, customer=coNo)[0] if fmDt <= o["slRlseDt"] <= toDt]}

    @router.get(path + "/bil/list")
    def bills(fmDt: date, toDt: date, coNo: str = "", s=Depends(service)):
        return {"items":sorted([b for b in report(s)[4].values() if fmDt <= b["cltBilDt"] <= toDt
                               and (not coNo or b["coNo"] == coNo)], key=lambda b:b["cltBilNo"], reverse=True)}

    @router.get(path + "/bil/detail/{number}")
    def detail(number: str, s=Depends(service)):
        b = report(s)[4].get(number)
        require(b, "수금 내역을 찾을 수 없습니다.")
        return b

    @router.post(path + "/bil/insert")
    def create(payload: Bill, s=Depends(service)):
        return write_bill(s, payload, "create")

    @router.put(path + "/bil/update")
    def update(payload: Bill, s=Depends(service)):
        return write_bill(s, payload, "update")

    @router.delete(path + "/bil/delete")
    def delete(payload: Cancel, s=Depends(service)):
        return write_bill(s, payload, "delete")

    @router.get(path + "/status/summary")
    def summary(ym: str, coNo: str = "", s=Depends(service)):
        return report(s,ym,coNo)[2]

    @router.get(path + "/status/co/month/list")
    def customers(ym: str, coNo: str = "", s=Depends(service)):
        return {"items":report(s,ym,coNo)[1]}

    @router.get(path + "/status/list")
    def status(ym: str, coNo: str = "", s=Depends(service)):
        return {"items":report(s,ym,coNo)[0]}

    @router.get(path + "/status/history/{number}")
    def history(number: str, ym: str, s=Depends(service)):
        return {"items":sorted([r for r in report(s,ym)[3] if r["slRlseNo"]==number],
                               key=lambda r:r["cltBilDt"], reverse=True)}
