"""메뉴별 조회 모델. 실제 입력값과 집계값을 분리하고 회사 안에서만 참조를 해석한다."""
from collections import defaultdict
from dataclasses import asdict
from datetime import datetime, timedelta, time, date
from decimal import Decimal
from statistics import stdev, mean

from .catalog import FORMS
from .reference import lookup
from .sales import balances
from .service import now, interval, stock_events, stock_order, delta, require

# 같은 서식은 여러 업무의 진입점에서 사용하되 원장은 하나만 유지한다.
PAGES = {
    "parts": "parts items", "partners": "partners", "equipment": "machines",
    "outgoing": "moves items", "other-in": "moves items", "other-out": "moves items",
    "work": "checks", "incoming_list": "incoming_history",
    "self_list": "self_history", "work_list": "work_history",
    "utilities": "utilities machines", "product": "products tools capacity",
    "hole": "rates", "products": "product_list",
    "order": "orders", "order_list": "order_status delivery", "plan": "orders",
    "pcb": "pcb", "run": "runs completions", "history": "run_list",
    "wip": "wip", "daily": "sales settlement completions", "delivery": "delivery shipments",
    "check": "checks", "final": "finals shipments", "shipping": "shipments",
    "sub-in": "received moves items", "sub-use": "used moves", "sub-stock": "stock supplied items",
    "statement": "statement moves", "ledger": "ledger moves", "stock-ledger": "daily_stock",
    "receive": "moves items", "receive_list": "receipts", "dispatch_list": "issues shipped",
    "balance": "ledger stock supplied", "inspection_list": "test_history", "purchase_request": "requests rules items",
    "sub-order": "purchases requests rules items", "sub-orders": "purchase_list requests",
    "incoming": "incoming", "monitor": "monitor signals machines",
    "eq-output": "output", "eq-pm": "pm maintenance", "eq-alarm": "alerts signals machines",
    "eq-replacement": "replacement spare", "eq-spare": "spare items moves",
    "eq-check": "maintenance pm", "eq-tf": "tf", "q-gauge": "gauges",
    "q-yield": "yield checks finals", "q-capability": "capability samples",
    "q-complaint": "complaints", "q-claim": "claims complaints", "q-bit": "bits signals",
    "q-spc": "samples capability", "uph": "uph", "lead": "lead",
}

REPORTS = {}


def report(key, title, columns, hint="", chart=None):
    def register(fn):
        REPORTS[key] = (title, columns.split("|"), hint, chart, fn)
        return fn
    return register


def pct(n, d):
    return round(100 * n / d, 2) if d else None


def days(start, end):
    return (end - start).days


def group(rows, *keys):
    result = defaultdict(list)
    for r in rows:
        result[tuple(r[k] for k in keys)].append(r)
    return result


def total(rows, key="qty"):
    return sum(r[key] or 0 for r in rows)


class View:
    def __init__(self, store, start=None, end=None, search=""):
        self.s = store
        self.start, self.end = start, end
        self.search = search.strip().casefold()
        self.today = now().date()
        self.metrics = []
        self.lookup = {}
        self.series = []

    def within(self, d):
        # 설치일이 없는 보유 설비는 기간 검색에서도 누락시키지 않는다.
        return d is None or ((not self.start or d >= self.start) and (not self.end or d <= self.end))

    def rows(self, key, column="day"):
        return [r for r in self.s.all(key) if self.within(r[column])]

    def metric(self, label, value, unit="", target=None):
        self.metrics.append(dict(label=label, value=value, unit=unit, target=target))

    def label(self, key, uid):
        return self.s.label(key, uid)

    def ref(self, key, uid):
        return self.s.get(key, uid)

    def by(self, key, field, value):
        index = (key, field)
        if index not in self.lookup:
            self.lookup[index] = group(self.s.all(key), field)
        return self.lookup[index].get((value,), [])

    def order(self, lot):
        r = self.ref("orders", lot)
        return r, self.ref("products", r["product"])

    def display(self, key, row):
        result = {f.label: self.label(f.ref, row[f.key]) if f.ref else row[f.key] for f in FORMS[key].fields}
        if row.get("lot"):
            order, product = self.order(row["lot"])
            result.update({"제품명": product["name"], "고객사": product["customer"],
                           "툴 · 레이어": self.label("tools", order["tool"])})
        if key == "products":
            result["등록 툴 수"] = len(self.by("tools", "product", row["id"]))
        if key in ("moves", "signals"):
            result.setdefault("제품명", "")
            result.setdefault("고객사", "")
            result.setdefault("툴 · 레이어", "")
        if key == "incoming":
            req = self.ref("requests", self.ref("purchases", row["purchase"])["request"])
            result["품목"] = self.label("items", req["item"])
            result["합격 수량"] = row["qty"] - row["defect"]
        if key == "orders":
            result["작업지시번호"] = "WO-" + row["lot_no"]
            result["고객사"] = self.ref("products", row["product"])["customer"]
            result["출하검사"] = "합격" if any(x["result"] == "합격" for x in self.by("finals", "lot", row["id"])) else "재공"
        if key == "rates":
            result["고객사"] = self.ref("products", row["product"])["customer"]
        if key == "plans":
            cap = next((x for x in self.by("capacity", "product", order["product"]) if x["machine"] == row["machine"]), None)
            result["예상 시간 (h)"] = round(row["qty"] / cap["speed"], 2) if cap else "능력 미등록"
        if key == "runs":
            start, end = interval(row)
            result["진행"] = "완료" if row["end_time"] else "작업 중"
            result["양품 수량"] = row["qty"] - row["defect"] if row["end_time"] else None
            result["가동 (분)"] = int((end-start).total_seconds()/60) if row["end_time"] else None
            result["완료일"] = end.date() if row["end_time"] else None
        if key == "completions":
            result.update({"장당 홀 수": row["holes"], "적용 단가": row["applied_rate"],
                           "작업 매출 (원)": row["qty"] * row["holes"] * row["applied_rate"]})
        if key in ("requests", "purchases"):
            req = row if key == "requests" else self.ref("requests", row["request"])
            result.update({"품목": self.label("items", req["item"]), "수량": req["qty"],
                           "금액 (원)": req["qty"] * req["price"], "결재 상태": req["decision"],
                           "청구자": req["created_by"], "승인자": req["approver"], "결재 시각": req["decided_at"]})
        if key in ("pm", "gauges"):
            last = max((x["day"] for x in self.by("maintenance", "pm", row["id"])
                        if x["result"] != "조치 필요"), default=None) if key == "pm" else row["day"]
            next_day = last + timedelta(days=row["cycle"]) if last else row["day"]
            result.update({"차기 예정일": next_day, "잔여 일수": days(self.today, next_day),
                           "일정": "기한 초과" if next_day < self.today else "예정"})
        if key == "samples":
            result["판정"] = "규격 내" if row["low"] <= row["value"] <= row["high"] else "규격 이탈"
        result["비고"] = result.pop("비고")
        return result

    def option(self, ref, x):
        uid = x["id"]
        o = dict(value=uid, label=self.label(ref, uid), parent=x.get("product"),
                 price=x.get("price"), kind=x.get("kind"), stage=x.get("stage"), due=x.get("due"))
        if ref == "orders":
            product = self.ref("products", x["product"])
            runs = self.by("runs", "lot", uid)
            o.update(route=x["route"], qty=x["qty"], customer=product["customer"],
                     speeds={c["machine"]: c["speed"] for c in self.by("capacity", "product", x["product"])},
                     runs=[{"id": r["id"], "machine": r["machine"], "qty": r["qty"]-r["defect"]} for r in runs],
                     passed=any(a["result"] == "합격" for a in self.by("finals", "lot", uid)),
                     remaining=x["qty"]-total(self.by("shipments", "lot", uid)),
                     made={step: sum(r["qty"]-r["defect"] for r in runs if r["end_time"]
                                     and self.ref("machines", r["machine"])["stage"] == step)
                           - sum(a["qty"] for a in self.by("completions", "lot", uid) if a["process"] == step)
                           for step in x["route"].split(" → ")})
            if not x["order_no"]:
                o["label"] = x["lot_no"] + " · 생산계획"
            else:
                o["label"] += " · 주문"
            o["label"] += f" · {product['code']} · {product['name']} · {x['route']} · {x['qty']}장"
        elif ref == "requests":
            o["used"] = bool(self.by("purchases", "request", uid))
            o["label"] += f" · {self.label('items', x['item'])} · {x['qty']}"
        elif ref == "purchases":
            req = self.ref("requests", x["request"])
            passed = sum(a["qty"] - a["defect"] for a in self.by("incoming", "purchase", uid))
            o.update(item=req["item"], untested=req["qty"]-passed,
                     available=passed-total(self.by("moves", "purchase", uid)))
            o["label"] += " · " + self.label("items", req["item"])
        return o

    def build(self, page, key):
        require(key in PAGES.get(page, "").split(), "해당 메뉴에 없는 화면입니다.")
        store = self.s
        tabs = [{"key": k, "title": FORMS[k].title if k in FORMS else REPORTS[k][0]} for k in PAGES[page].split()]
        fields, rows, chart, date_label = [], [], None, None
        editable = key in FORMS and store.role != "read" and (key != "rules" or store.role == "admin")
        if key in FORMS:
            form = FORMS[key]
            title, note = form.title, form.note
            if key == "moves" and page == "receive":
                note = "정입고는 검사에 합격한 발주를 선택하세요. 발주 없는 일반 입고는 품목 기타입고, 사급 원판은 고객사를 선택하세요."
            if key == "moves" and page == "other-in":
                note = "발주가 없는 입고와 연마 후 재입고를 기록합니다. 발주 건은 품목 정입고에서 처리하세요."
            if key == "checks" and page in ("check", "work"):
                title = "자주검사" if page == "check" else "계획생산 작업검사"
            for f in form.fields:
                field = asdict(f)
                target = lookup(key, f.key)
                if target and editable:
                    field["options"] = store.options(target)
                    if f.key == "owner":
                        field["default"] = store.user
                if f.ref and editable:
                    choices = store.all(f.ref)
                    if key == "replacement" and f.key == "item":
                        choices = [r for r in choices if r["kind"] == "스페어"]
                    if f.key == "request":
                        choices = [r for r in choices if r["decision"] == "승인"]
                    if key == "moves" and page == "other-in" and f.key == "purchase":
                        choices = []
                    if key == "requests" and f.key == "item":
                        choices = [r for r in choices if r["kind"] != "원판사급"]
                    field["options"] = [self.option(f.ref, r) for r in choices]
                if f.key == "kind" and page in ("work", "check"):
                    field["default"] = "작업검사" if page == "work" else "자주검사"
                    field["choices"] = [field["default"]]
                if key == "moves" and f.key == "action":
                    if page in ("outgoing", "other-out"):
                        field["default"] = "사용"
                        field["choices"] = ["사용", "연마출고", "폐기", "연마폐기"]
                    if page == "other-in":
                        field["choices"] = ["입고", "재입고"]
                if not (key == "moves" and page == "other-in" and f.key == "purchase"):
                    fields.append(field)
            date_key = next((f for f in form.fields if f.kind == "date"), None)
            date_label = date_key.label if date_key else None
            source = self.rows(key, date_key.key) if date_key else store.all(key)
            if key == "moves" and page in ("other-in", "outgoing", "other-out"):
                source = [x for x in source if (x["action"] in ("입고", "재입고")) == (page == "other-in")]
                if page == "other-in":
                    source = [x for x in source if not x["purchase"]]
            if page in ("work", "check"):
                source = [r for r in source if r["kind"] == ("작업검사" if page == "work" else "자주검사")]
            if key == "orders":
                source = [x for x in source if bool(x["order_no"]) == (page == "order")]
                if page == "plan":
                    title = "생산계획"
                    date_label = "지시일"
                    note = "수주 없이 제품과 툴을 선택해 작업지시를 발행합니다. 발행한 LOT는 실적등록에서 바로 선택할 수 있습니다."
                    for field in fields:
                        field["label"] = {"received": "지시일", "due": "목표일"}.get(field["key"], field["label"])
                    fields = [f for f in fields if f["key"] not in ("order_no", "order_line")]
                source.sort(key=lambda r: r["updated_at"], reverse=True)
            else:
                source.sort(key=lambda r: (r.get("day") or date.min, r["updated_at"]), reverse=True)
            cols = [f["label"] for f in fields] if page == "plan" else [f.label for f in form.fields]
            for r in source:
                cells = self.display(key, r)
                if page == "plan":
                    cells = {{"수주 접수일": "지시일", "납기일": "목표일"}.get(k, k): val
                             for k, val in cells.items() if k not in ("수주번호", "수주 순번")}
                cols = list(cells)
                can_decide = (key == "requests" and r["decision"] == "대기"
                              and store.user == r["approver"] and store.user != r["created_by"])
                rows.append({"id": r["id"], "version": r["version"], "cells": cells,
                             "productId": r.get("product") if key in ("tools", "capacity") else None,
                             "values": {f.key: r[f.key] for f in form.fields} if editable else {},
                             "canDecide": can_decide})
        else:
            title, cols, note, chart, fn = REPORTS[key]
            if key not in ("product_list", "monitor"):
                date_label = "조회 기간"
            for i, values in enumerate(fn(self, key)):
                rows.append({"id": str(i), "cells": dict(zip(cols, values, strict=True))})
        if self.search and key != "sales":
            rows = [r for r in rows if self.search in " ".join(str(v) for v in r["cells"].values()).casefold()]
        return dict(title=title, note=note, fields=fields, editable=editable, tabs=tabs, dateLabel=date_label,
                    rows=rows, columns=cols, metrics=self.metrics, chart=chart, user=store.user, series=self.series)


@report("product_list", "제품등록현황", "고객사|품번|제품명|규격|장당 면적 (㎡)|툴 번호|레이어|주경 (mm)|장당 홀 수|가공 기준")
def products(v, _):
    for p in v.s.all("products"):
        steps = sorted(v.by("pcb", "product", p["id"]), key=lambda x: x["sequence"])
        for tool in v.by("tools", "product", p["id"]) or [{}]:
            yield (p["customer"], p["code"], p["name"], p["spec"], p["area"], tool.get("tool_no"),
                   tool.get("layer"), tool.get("diameter"), tool.get("holes"), " → ".join(x["stage"] for x in steps))


@report("sales", "일자별 매출현황", "완료일|고객사|사업부|가공 구분|작업 건수|완료 수량|가공 홀 수|작업 매출 (원)",
        "작업완료 등록 기준입니다. 생산실적·출고 정산·수금과 구분하며 부가세를 포함하지 않습니다.", ["완료일", "작업 매출 (원)"])
def sales(v, _):
    summary = defaultdict(lambda: [0, 0, 0, Decimal(0)])
    amounts = defaultdict(Decimal)
    for r in v.rows("completions"):
        order, p = v.order(r["lot"])
        division = "CNC" if r["process"] == "CNC" else "레이저"
        if v.search and v.search not in " ".join(map(str, (order["lot_no"], order["order_no"], p["code"],
                p["name"], p["customer"], division, r["process"], r["day"]))).casefold():
            continue
        a = summary[r["day"], p["customer"], division, r["process"]]
        holes = r["qty"] * r["holes"]
        value = holes * r["applied_rate"]
        amounts[division] += value
        a[0] += 1
        a[1] += r["qty"]
        a[2] += holes
        a[3] += value
    for label in ("CNC", "레이저"):
        v.metric(label, amounts[label], "원")
    v.metric("작업완료 매출", sum(amounts.values()), "원")
    for k, a in sorted(summary.items(), reverse=True):
        yield (*k, *a)


@report("settlement", "월별 사급 정산", "귀속월|고객사|작업완료 매출|사급 사용 차감액|차감 후 금액",
        "조회 기간의 예상 정산액입니다. 정산 원장에 전표를 생성하지 않습니다.")
def settlement(v, _):
    result = defaultdict(lambda: [Decimal(0), Decimal(0)])
    for r in v.rows("completions"):
        result[r["day"].strftime("%Y-%m"), v.order(r["lot"])[1]["customer"]][0] += r["qty"] * r["holes"] * r["applied_rate"]
    for m in v.rows("moves"):
        if m["deduct"]:
            result[m["day"].strftime("%Y-%m"), m["customer"]][1] += m["deduct"]
    for k, (value, charge) in sorted(result.items()):
        yield (*k, value, charge, value-charge)


@report("delivery", "납기달성(준수율) 현황", "납기일|LOT|고객사|제품|LOT 지시량|출하량|최종 출하일|판정|지연 일수",
        "납기일로 조회합니다. 납기가 지난 미출하 건과 완납 건을 분모로 사용합니다.")
@report("lead", "납기소요일", "출하월|완납 LOT|평균 소요일|최소 일수|최대 일수|목표 (일)",
        "완납한 LOT의 최종 출하일에서 수주 접수일을 뺀 일수입니다. 당일 출하는 0일입니다.", ["출하월", "평균 소요일"])
@report("wip", "생산재공현황", "납기일|LOT|고객사|제품|가공 경로|지시량|최근 공정|최종 실적일|검사 상태",
        "납기일 기준입니다. 출하검사 합격 전까지 재공으로 표시합니다.")
def deliveries(v, key):
    lead = defaultdict(list)
    count = met = pending = 0
    for o in sorted(v.s.all("orders"), key=lambda x: x["due"]):
        if key != "wip" and not o["order_no"]:
            continue
        p = v.ref("products", o["product"])
        shipments = v.by("shipments", "lot", o["id"])
        shipped = total(shipments)
        finished = max(x["day"] for x in shipments) if shipped == o["qty"] else None
        if key == "lead":
            if finished and v.within(finished):
                lead[finished.strftime("%Y-%m")].append(days(o["received"], finished))
            continue
        if not v.within(o["due"]):
            continue
        base = (o["due"], o["lot_no"], p["customer"], p["name"])
        if key == "wip":
            inspections = v.by("finals", "lot", o["id"])
            if any(x["result"] == "합격" for x in inspections):
                continue
            runs = v.by("runs", "lot", o["id"])
            recent = max(runs, key=lambda x: interval(x)[0], default=None)
            yield (*base, o["route"], o["qty"], v.ref("machines", recent["machine"])["stage"] if recent else "대기",
                   recent["day"] if recent else None, "재검사" if inspections else "검사 전")
        else:
            delay = max(0, days(o["due"], finished or v.today))
            status = ("지연" if delay else "준수") if finished else ("미출하 지연" if delay else "진행 중")
            count += int(bool(finished or delay))
            met += int(status == "준수")
            pending += int(not finished)
            yield (*base, o["qty"], shipped, finished, status, delay)
    if key == "delivery":
        v.metric("납기 준수율", pct(met, count), "%")
        v.metric("준수 / 평가", f"{met} / {count}", "건")
        v.metric("미완납", pending, "건")
    if key == "lead":
        values = [x for arr in lead.values() for x in arr]
        v.metric("평균 납기소요일", round(mean(values), 2) if values else None, "일", 1.3)
        v.metric("완납 LOT", len(values), "건")
        v.metric("기준", 1.67, "일")
        for month, a in sorted(lead.items()):
            yield month, len(a), round(mean(a), 2), min(a), max(a), 1.3


@report("run_list", "실적현황", "작업일|LOT|고객사|제품|공정|설비|시작|종료|투입량|양품|불량|가동 (분)|작업자")
@report("output", "설비별생산현황", "완료일|설비|공정|작업 건수|투입량|양품|불량|수율 (%)|가동 (분)|시간당 양품",
        "완료된 설비 실적만 집계합니다.", ["설비", "양품"])
@report("uph", "시간당 생산량", "완료월|B1 (㎡)|B2 (㎡)|Laser CO₂ (㎡)|생산 면적 (㎡)|가동시간 (h)|시간당 생산량|목표 (㎡/h)",
        "주력 3개 분류의 최종 가공 양품만 집계합니다. 병렬 설비별 실제 가동시간을 더하며 작업 중인 건은 제외합니다.", ["완료월", "시간당 생산량"])
def production(v, key):
    result = defaultdict(list)
    areas = defaultdict(lambda: defaultdict(Decimal))
    minutes = defaultdict(int)
    for r in sorted(v.s.all("runs"), key=lambda x: interval(x)[0], reverse=True):
        start, end = interval(r)
        machine = v.ref("machines", r["machine"])
        o, p = v.order(r["lot"])
        n = int((end-start).total_seconds()/60) if r["end_time"] else None
        good = r["qty"]-r["defect"]
        if key == "run_list" and v.within(r["day"]):
            yield (r["day"], o["lot_no"], p["customer"], p["name"], machine["stage"], machine["code"],
                   r["start_time"], r["end_time"], r["qty"], good if n else None, r["defect"], n, r["owner"])
        if not n or not v.within(end.date()):
            continue
        if key == "output":
            result[end.date(), machine["code"], machine["stage"]].append((r["qty"], good, n))
        if key == "uph" and p["series"] != "기타" and machine["stage"] == o["route"].split(" → ")[-1]:
            m = end.strftime("%Y-%m")
            areas[m][p["series"]] += good * p["area"]
            minutes[m] += n
    for k, arr in sorted(result.items(), reverse=True):
        inputs, good, n = map(sum, zip(*arr))
        yield (*k, len(arr), inputs, good, inputs-good, pct(good, inputs), n, round(good*60/n, 2))
    if key == "uph":
        area = sum(sum(a.values()) for a in areas.values())
        n = sum(minutes.values())
        v.metric("시간당 생산량", round(area*60/n, 2) if n else None, "㎡/h", 115.9)
        v.metric("생산 면적", area, "㎡")
        v.metric("가동시간", round(n/60, 2), "h")
        for m, a in sorted(areas.items()):
            yield (m, a["B1"], a["B2"], a["Laser CO₂"], sum(a.values()), round(minutes[m]/60, 2),
                   round(sum(a.values())*60/minutes[m], 2), 115.9)


@report("purchase_list", "부자재 발주현황", "발주일|발주번호|공급사|납기일|품목|발주 수량|금액 (원)|검사 합격|입고|미입고|상태")
def purchase(v, _):
    for po in v.rows("purchases"):
        req = v.ref("requests", po["request"])
        received = total(v.by("moves", "purchase", po["id"]))
        passed = sum(x["qty"]-x["defect"] for x in v.by("incoming", "purchase", po["id"]))
        pending = req["qty"]-received
        yield (po["day"], po["code"], po["vendor"], po["due"], v.label("items", req["item"]),
               req["qty"], req["qty"]*req["price"], passed, received, pending,
               "완납" if not pending else "지연" if po["due"] < v.today else "부분 입고" if received else "대기")


MOVES = "일자|품목코드|품목명|구분|단위|사급 고객사|유형|입고|출고|가용 잔량|연마 중|연마 증감|LOT|발주번호|비고"
STOCK = "품목코드|품목명|구분|단위|사급 고객사|기초|입고|출고|기말|연마 중|안전 재고|상태"
BALANCE = "기간 시작 전 수불을 기초로 이월합니다. 연마 중인 비트는 가용 수량에서 제외합니다."


@report("receipts", "입고현황", MOVES, "전용 수불의 입고·재입고 내역입니다.")
@report("issues", "출고현황", MOVES, "자재 출고와 부속 교체 내역입니다. 제품 판매출고는 출하 내역에서 조회합니다.")
@report("statement", "자재수불명세서", MOVES, BALANCE)
@report("received", "부자재입고현황", MOVES, "비트·부자재·스페어의 입고와 연마 후 재입고입니다.")
@report("used", "부자재사용현황", MOVES, "사용·교체·폐기만 집계합니다. 연마 출고는 수불명세서에서 확인하세요.")
@report("ledger", "자재수불장", STOCK, BALANCE)
@report("daily_stock", "재고일자별원장", "일자|" + STOCK, "변동이 있는 날의 기초·입고·출고·기말을 품목별로 표시합니다.")
@report("stock", "부자재재고현황", STOCK, BALANCE)
@report("supplied", "원판사급 재공", STOCK, "고객사별 수량만 파악하며 재고 자산 평가에서는 분리합니다.")
@report("spare", "부속 스페어 관리", STOCK, "부속 교체 이력을 출고량에 자동 반영합니다.")
def inventory(v, key):
    totals = defaultdict(lambda: [0, 0, 0, 0, 0])
    daily = {}
    for item in v.s.all("items"):
        if item["kind"] != "원판사급":
            totals[item["id"], None] = [0]*5

    def describe(i, cust):
        return (i["code"], i["name"], i["kind"], i["unit"], cust)

    def include(i):
        kind = i["kind"]
        if key == "spare":
            return kind == "스페어"
        if key == "supplied":
            return kind == "원판사급"
        if key in ("stock", "received", "used"):
            return kind in ("비트", "부자재", "스페어")
        return True

    for r in sorted(stock_events(v.s), key=stock_order):
        d, ident, cust = r["day"], r["item"], r.get("customer")
        item = v.ref("items", ident)
        if (v.end and d > v.end) or not include(item):
            continue
        a = totals[ident, cust]
        added, grinding = delta(r)
        a[3] += added
        a[4] += grinding
        if v.start and d < v.start:
            a[0] += added
            continue
        inc, out = max(added, 0), max(-added, 0)
        a[1] += inc
        a[2] += out
        b = daily.setdefault((d, ident, cust), [a[3]-added, 0, 0, 0, 0])
        b[1] += inc
        b[2] += out
        b[3:] = a[3:]
        if (key == "statement" or (key == "receipts" and inc) or (key == "issues" and (out or r["action"] == "연마폐기"))
                or (key == "received" and inc)
                or (key == "used" and r["action"] in ("사용", "부속교체", "폐기", "연마폐기"))):
            yield (d, *describe(item, cust), r["action"], inc, out, a[3], a[4], grinding,
                   v.label("orders", r.get("lot")), v.label("purchases", r.get("purchase")), r["memo"])
    if key in ("statement", "received", "used", "receipts", "issues"):
        return
    for keys, a in (daily if key == "daily_stock" else totals).items():
        i = v.ref("items", keys[-2])
        if include(i):
            yield (*keys[:-2], *describe(i, keys[-1]), *a, i["minimum"], "부족" if a[3] < i["minimum"] else "정상")


def stamp(r):
    return datetime.combine(r["day"], time.fromisoformat(r["clock"]))


@report("monitor", "설비 감시/알림 모니터링", "설비|설비명|라인|공정|가동 상태|최근 수신|온도 (℃)|진동 (mm/s)|도어|최근 이벤트|경보",
        "마지막으로 등록된 로그입니다. 30초 간격으로 다시 조회합니다. 실제 수집기 연결 전의 정보는 현장 상태와 다를 수 있습니다.")
@report("alerts", "설비중복(중대)알람", "일자|시각|설비|이벤트|오류코드|구간 (분)|횟수|기준|경보 사유",
        "같은 설비의 동일 오류코드 또는 비트 파손이 설정된 시간 안에 반복되는지 확인합니다.")
@report("bits", "Bit파손 트렌드관리", "발생일|설비|라인|공정|파손 횟수|반복 경보",
        "설비별 비트 파손 로그 기준입니다.", ["발생일", "파손 횟수"])
def monitoring(v, key):
    from collections import deque
    bits = defaultdict(lambda: [0, 0])
    warned = 0
    for m in v.s.all("machines"):
        signals = sorted(v.by("signals", "machine", m["id"]), key=stamp)
        counters = defaultdict(deque)
        state, temp, vib, door = "미수집", None, None, "미수집"
        reasons = []
        for r in signals:
            reasons = []
            if r["event"] in ("가동", "정지"):
                state = r["event"]
            if r["temp"] is not None:
                temp = r["temp"]
            if r["vibration"] is not None:
                vib = r["vibration"]
            if r["door"] != "미수집":
                door = r["door"]
            for field, val, label in (("temp", temp, "온도"), ("vibration", vib, "진동")):
                if m[field] is not None and val is not None and val > m[field]:
                    reasons.append(label + " 상한 초과")
            queue = counters[r["event"], r["error_code"] if r["event"] == "오류" else None]
            if r["event"] in ("오류", "비트파손"):
                queue.append(stamp(r))
                while queue and queue[0] < stamp(r)-timedelta(minutes=m["window"]):
                    queue.popleft()
                if len(queue) >= m["threshold"]:
                    reasons.append("반복 " + r["event"])
            if key == "bits" and v.within(r["day"]) and r["event"] == "비트파손":
                b = bits[r["day"], m["code"], m["line"], m["stage"]]
                b[0] += 1
                b[1] += int(len(queue) >= m["threshold"])
            if key == "alerts" and reasons and v.within(r["day"]):
                yield (r["day"], r["clock"], m["code"], r["event"], r["error_code"], m["window"], len(queue),
                       m["threshold"], " · ".join(reasons))
        if key == "monitor":
            warned += int(bool(reasons))
            yield (m["code"], m["name"], m["line"], m["stage"], state,
                   stamp(signals[-1]) if signals else None, temp, vib, door,
                   signals[-1]["event"] if signals else None, " · ".join(reasons) or "—")
    if key == "monitor":
        v.metric("등록 설비", len(v.s.all("machines")), "대")
        v.metric("최근 이벤트 경보", warned, "대")
        v.metric("로그 없음", sum(not v.by("signals", "machine", m["id"]) for m in v.s.all("machines")), "대")
    for k, a in sorted(bits.items()):
        yield (*k, *a)


@report("yield", "수율/불량률", "검사일|검사 종류|공정|검사량|양품|불량|수율 (%)|불량률 (%)",
        "수입·공정·출하검사별 검사 수량을 분모로 사용합니다. 재검사도 별도 검사로 집계합니다.")
def quality(v, _):
    groups = defaultdict(list)
    for r in v.rows("incoming") + v.rows("checks") + v.rows("finals"):
        kind, stage = ("수입검사", "입고") if "purchase" in r else ("출하검사", "출하")
        groups[r["day"], r.get("kind", kind), r.get("stage", stage)].append(r)
    for k, arr in sorted(groups.items(), reverse=True):
        n, bad = total(arr), total(arr, "defect")
        yield (*k, n, n-bad, bad, pct(n-bad, n), pct(bad, n))


@report("claims", "클레임 트렌드관리", "접수월|고객사|유형|접수 건수|불만 수량|클레임 금액|미완료|완료율 (%)",
        "접수월 단위 고객사별 집계입니다.", ["접수월", "접수 건수"])
def claims(v, _):
    groups = defaultdict(list)
    for r in v.rows("complaints"):
        groups[r["day"].strftime("%Y-%m"), v.order(r["lot"])[1]["customer"], r["kind"]].append(r)
    for k, arr in sorted(groups.items()):
        n = sum(x["status"] == "완료" for x in arr)
        yield (*k, len(arr), total(arr), total(arr, "cost"), len(arr)-n, pct(n, len(arr)))


@report("capability", "공정능력관리도", "제품|설비|항목|단위|하한|상한|표본 수|평균|군내 표준편차|Cp|Cpk|전체 표준편차|Pp|Ppk|규격 이탈",
        "동일 제품·설비·항목·단위·규격별로 구분합니다. Cp·Cpk는 이동범위 기준, Pp·Ppk는 전체 표본 기준입니다. 표본 부족이나 편차 0인 경우 지수를 비웁니다.")
def capability(v, _):
    groups = defaultdict(list)
    for r in sorted(v.rows("samples"), key=stamp):
        groups[v.order(r["lot"])[1]["code"], v.ref("machines", r["machine"])["code"],
               r["feature"], r["unit"], r["low"], r["high"]].append(r)
    for k, rows in groups.items():
        a = [r["value"] for r in rows]
        low, high = k[-2:]
        avg = mean(a)
        sd = stdev(a) if len(a) > 1 else None
        if v.search and v.search not in " ".join(map(str, k)).casefold():
            continue
        # I-MR 개별값 관리도. 연속 관측치의 이동범위 평균으로 군내 편차를 추정한다.
        mr = mean(abs(b-a0) for a0, b in zip(a, a[1:])) if len(a) > 1 else None
        sigma = mr/Decimal("1.128") if mr else None
        v.series.append(dict(label=" · ".join(map(str,k)), low=low, high=high, center=avg,
            lcl=avg-3*sigma if sigma else None, ucl=avg+3*sigma if sigma else None,
            points=[{"x": stamp(x), "y": x["value"]} for x in rows[-60:]]))
        yield (*k, len(a), round(avg, 6), round(sigma, 6) if sigma else None,
               round((high-low)/(6*sigma), 3) if sigma else None,
               round(min(high-avg, avg-low)/(3*sigma), 3) if sigma else None,
               round(sd, 6) if sd is not None else None,
               round((high-low)/(6*sd), 3) if sd else None,
               round(min(high-avg, avg-low)/(3*sd), 3) if sd else None,
               sum(x < low or x > high for x in a))


@report("order_status", "수주현황", "접수일|수주번호|순번|LOT|고객사|제품|상세 수주량|상세 미지시 잔량|LOT 지시량|출하량|LOT 미출하량|진행 상태|툴·레이어|작업 경로|납기일",
        "상세 수주량과 미지시 잔량은 같은 순번의 모든 LOT에 공통입니다. 합계는 수주등록(대일)에서 확인하세요. 이전 LOT는 상세 수량을 표시하지 않습니다.")
def orders(v, _):
    details = {}
    for h in balances(v.s):
        if not v.within(h["day"]):
            continue
        for x in h["lines"]:
            details[h["code"], x["seq"]] = x
            if not x["issued"]:
                yield (h["day"], h["code"], x["seq"], None, h["customer"], x["label"], x["qty"],
                       x["remaining"], 0, 0, 0, "미지시", None, None, x["due"])
    for o in sorted(v.rows("orders", "received"), key=lambda r: r["due"]):
        if not o["order_no"]:
            continue
        uid = o["id"]
        shipped = total(v.by("shipments", "lot", uid))
        passed = any(x["result"] == "합격" for x in v.by("finals", "lot", uid))
        state = ("완납" if shipped == o["qty"] else "부분 출하" if shipped else "출하 대기" if passed
                 else "재공" if v.by("runs", "lot", uid) else "계획" if v.by("plans", "lot", uid) else "지시")
        detail = details.get((o["order_no"], o["order_line"]), {})
        yield (o["received"], o["order_no"], o["order_line"], o["lot_no"],
               v.ref("products", o["product"])["customer"], v.label("products", o["product"]),
               detail.get("qty"), detail.get("remaining"), o["qty"], shipped, o["qty"]-shipped,
               state, v.label("tools", o["tool"]), o["route"], o["due"])


@report("shipped", "출하 내역", "출하일|출하번호|LOT|수주번호|고객사|제품|출하량|담당자")
def shipped(v, _):
    for r in v.rows("shipments"):
        o, p = v.order(r["lot"])
        yield r["day"], r["delivery"], o["lot_no"], o["order_no"], p["customer"], p["name"], r["qty"], r["created_by"]


@report("test_history", "출하검사 현황", "검사일|LOT|제품|고객사|판정|검사 수량|불량|불량 사유|검사자")
def inspections(v, _):
    for r in v.rows("finals"):
        o, p = v.order(r["lot"])
        yield r["day"], o["lot_no"], p["name"], p["customer"], r["result"], r["qty"], r["defect"], r["reason"], r["owner"]


@report("incoming_history", "수입검사 현황", "검사일|발주번호|품목|검사 수량|합격 수량|불량|불량 사유|검사자")
def incoming_history(v, _):
    for x in v.rows("incoming"):
        po = v.ref("purchases", x["purchase"])
        req = v.ref("requests", po["request"])
        yield (x["day"], po["code"], v.label("items", req["item"]), x["qty"], x["qty"] - x["defect"],
               x["defect"], x["reason"], x["owner"])


@report("self_history", "자주검사 현황", "검사일|LOT|제품|공정|검사량|불량|불량 사유|검사자")
@report("work_history", "계획생산 작업검사 현황", "검사일|LOT|제품|공정|검사량|불량|불량 사유|검사자")
def check_history(v, key):
    for x in v.rows("checks"):
        if x["kind"] == ("자주검사" if key == "self_history" else "작업검사"):
            order, product = v.order(x["lot"])
            yield (x["day"], order["lot_no"], product["name"], x["stage"], x["qty"], x["defect"], x["reason"], x["owner"])
