"""수주 마스터·상세와 분할 지시. 한 회사의 변경은 같은 트랜잭션 잠금 안에서 처리한다."""
from collections import defaultdict
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy import func, select

from .schema import audit
from .service import now, require


class Detail(BaseModel):
    id: str | None = None
    product: str
    qty: int | str
    due: date
    memo: str | None = None


class SalesOrder(BaseModel):
    action: Literal["create", "update", "delete"]
    id: str | None = None
    version: int | None = None
    customer: str = ""
    day: date | None = None
    due: date | None = None
    owner: str = ""
    memo: str | None = None
    lines: list[Detail] = Field(default_factory=list, max_length=500)


def serial(s, entity, prefix):
    # 삭제된 번호도 재사용하지 않는다. 과거 직접 입력한 번호와의 충돌도 피한다.
    counter = s.db.scalar(select(func.count()).select_from(audit).where(
        audit.c.CHNL_CD == s.channel, audit.c.entity == entity, audit.c.action == "create"))
    used = {o["lot_no" if entity == "orders" else "order_no"].upper() for o in s.all("orders")}
    if entity == "sales_headers":
        used.update(h["code"] for h in s.all(entity))
    while True:
        counter += 1
        code = f"{prefix}-{now():%Y%m%d}-{counter:05d}"
        if code not in used:
            return code


def balances(s):
    issued = defaultdict(int)
    for o in s.all("orders"):
        issued[o["order_no"], o["order_line"]] += o["qty"]
    lines = defaultdict(list)
    for x in s.all("sales_lines"):
        h = s.get("sales_headers", x["header"])
        n = issued[h["code"], x["seq"]]
        lines[h["id"]].append(dict(x, issued=n, remaining=x["qty"] - n,
                                   label=s.label("products", x["product"])))
    return [dict(h, lines=sorted(lines[h["id"]], key=lambda r: r["seq"]))
            for h in sorted(s.all("sales_headers"), key=lambda r: r["code"], reverse=True)]


def read_sales(s):
    return dict(headers=balances(s), customers=s.options("고객사"), owners=s.options("owner"),
                user=s.user, editable=s.role != "read",
                products=[dict(value=p["id"], label=s.label("products", p["id"]), parent=p["customer"])
                          for p in s.all("products")])


def save_sales(s, data):
    s.lock()
    require((data.action == "create") == (data.id is None), "수주번호를 확인하세요.")
    old = s.get("sales_headers", data.id) if data.id else None
    code = old["code"] if old else serial(s, "sales_headers", "SO")
    prior = {x["id"]: x for x in s.all("sales_lines") if x["header"] == data.id}
    issued = defaultdict(int)
    for o in s.all("orders"):
        if o["order_no"] == code:
            issued[o["order_line"]] += o["qty"]
    if old:
        require(old["version"] == data.version, "수주가 변경되었습니다. 다시 조회하세요.")
    if data.action == "delete":
        require(not issued, "작업지시가 있는 수주는 삭제할 수 없습니다.")
        for x in prior.values():
            s.change("sales_lines", "delete", {}, x["id"], x["version"], batch=True)
        uid = s.change("sales_headers", "delete", {}, data.id, data.version, batch=True)
    else:
        require(data.lines, "상세를 한 행 이상 등록하세요.")
        if issued:
            require(data.customer == old["customer"] and data.day == old["day"],
                    "지시 후에는 고객사와 수주일을 변경할 수 없습니다.")
        uid = s.change("sales_headers", data.action, dict(code=code, customer=data.customer,
                       day=data.day, due=data.due, owner=data.owner, memo=data.memo),
                       data.id, data.version, batch=True)
        seq = max((x["seq"] for x in prior.values()), default=0)
        for line in data.lines:
            prev = prior.pop(line.id, None)
            require(not line.id or prev, "다른 수주의 상세이거나 중복된 행입니다.")
            require(s.get("products", line.product)["customer"] == data.customer, "고객사에 속한 제품을 선택하세요.")
            require(line.due >= data.day, "상세 납기일이 접수일보다 빠릅니다.")
            if not prev:
                seq += 1
            num = prev["seq"] if prev else seq
            if issued[num]:
                require(prev and prev["product"] == line.product and prev["due"] == line.due,
                        "지시한 상세의 제품과 납기는 고정됩니다.")
                require(len(str(line.qty)) <= 10 and str(line.qty).isdecimal() and int(line.qty) >= issued[num], "이미 지시한 수량보다 작습니다.")
            s.change("sales_lines", "update" if prev else "create",
                     dict(header=uid, seq=num, product=line.product, qty=line.qty, due=line.due, memo=line.memo),
                     line.id, prev["version"] if prev else None, batch=True)
        for x in prior.values():
            require(not issued[x["seq"]], "작업지시가 있는 상세는 삭제할 수 없습니다.")
            s.change("sales_lines", "delete", {}, x["id"], x["version"], batch=True)
    s.db.commit()
    return {"id": uid, "code": code}


def issue(s, page, change):
    s.lock()
    old = s.get("orders", change.id) if change.id else None
    require(change.action in ("create", "update", "delete"), "작업지시 동작을 확인하세요.")
    if old:
        require(bool(old["order_no"]) == (page == "order"), "지시 유형을 확인하세요.")
    v = change.values
    values = {}
    if change.action != "delete":
        values = {k: v.get(k) for k in ("qty", "route", "owner", "memo", "tool")}
        values["lot_no"] = old["lot_no"] if old else str(v.get("lot_no") or "").strip() or serial(s, "orders", "LOT")
    if page == "order":
        if old:
            header = next((h for h in s.all("sales_headers") if h["code"] == old["order_no"]), None)
            line = next((x for x in s.all("sales_lines") if header and x["header"] == header["id"]
                         and x["seq"] == old["order_line"]), None)
            require(line, "이전 방식으로 발행된 LOT는 조회 전용입니다.")
            require(v.get("line_id", line["id"]) == line["id"], "발행 후 수주 변경은 불가합니다.")
        else:
            line = s.get("sales_lines", v.get("line_id"))
            header = s.get("sales_headers", line["header"])
        if change.action != "delete":
            require(str(v.get("header_version")) == str(header["version"]), "수주가 변경되었습니다. 다시 조회하세요.")
            used = sum(o["qty"] for o in s.all("orders") if o["order_no"] == header["code"]
                       and o["order_line"] == line["seq"] and o["id"] != change.id)
            qty = str(v.get("qty", ""))
            require(qty.isdecimal() and len(qty) <= 10 and 0 < int(qty) <= line["qty"] - used,
                    f"수주 잔량을 확인하세요. 지시 가능 수량은 {line['qty'] - used}장입니다.")
            values.update(order_no=header["code"], order_line=line["seq"], product=line["product"],
                          received=header["day"], due=line["due"])
    elif change.action != "delete":
        values.update(order_no="", order_line=None, product=v.get("product"),
                      received=v.get("received"), due=v.get("due"))
    uid = s.change("orders", change.action, values, change.id, change.version, batch=True)
    s.db.commit()
    return uid
