"""대일전자 작업 흐름. 변경은 회사 단위로 직렬화하고 감사 이력과 함께 커밋한다."""
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation
import json
import uuid

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from .schema import tables, audit, access
from .catalog import FORMS
from .reference import master_options, lookup

KST = timezone(timedelta(hours=9))


def now():
    return datetime.now(KST).replace(tzinfo=None)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse(key, data):
    result = {}
    form = FORMS[key]
    require(set(data) <= {f.key for f in form.fields}, "허용되지 않은 입력 항목입니다.")
    for f in form.fields:
        raw = data.get(f.key)
        value = "" if raw is None else str(raw).strip()
        if key == "orders" and f.key == "order_no" and raw == "":
            # 수주가 없는 독립 작업지시. 기존 NOT NULL 컬럼을 그대로 유지한다.
            result[f.key] = ""
            continue
        if not value:
            require(not f.required, f"{f.label} 항목을 입력하세요.")
            result[f.key] = None
            continue
        try:
            if f.kind == "date":
                value = date.fromisoformat(value)
                require(1900 <= value.year <= 2199, "일자 범위를 확인하세요.")
            elif f.kind == "time":
                value = datetime.strptime(value, "%H:%M").strftime("%H:%M")
            elif f.kind in ("count", "integer"):
                value = int(value)
                require((1 if f.kind == "count" else 0) <= value <= 2_000_000_000, "수량 범위를 확인하세요.")
                if f.key in ("cycle", "window"):
                    require(value <= 36500 if f.key == "cycle" else value <= 525600, "관리 주기 범위를 확인하세요.")
            elif f.kind in ("signed", "positive", "money"):
                value = Decimal(value)
                require(value.is_finite() and abs(value) < 10**13 and value.as_tuple().exponent >= -6,
                        "숫자는 소수점 6자리까지 입력하세요.")
                require(f.kind == "signed" or value >= 0, "음수를 입력할 수 없습니다.")
                require(f.kind != "positive" or value > 0, "0보다 큰 값을 입력하세요.")
            else:
                require(len(value.encode("utf-16-le")) <= tables[key].c[f.key].type.length * 2,
                        "허용 길이를 초과했습니다.")
                require(not f.choices or value in f.choices, "선택값을 확인하세요.")
                if f.key in {"code", "lot_no", "customer", "tool_no", "layer", "vendor", "approver"}:
                    value = value.upper()
        except (ValueError, InvalidOperation, OverflowError) as exc:
            raise ValueError(f"{f.label} 입력값을 확인하세요.") from exc
        result[f.key] = value
    return result


def interval(row):
    def stamp(k):
        return datetime.combine(row["day"], time.fromisoformat(row[k]))
    start = stamp("start_time")
    end = stamp("end_time") if row["end_time"] else datetime.max
    if end < start:
        end += timedelta(days=1)
    return start, end


def stock_events(store):
    for m in store.all("moves"):
        yield m
    for r in store.all("replacement"):
        yield dict(r, action="부속교체", customer=None, deduct=None, lot=None, purchase=None)


def delta(row):
    n = row["qty"]
    return {"입고": (n, 0), "사용": (-n, 0), "부속교체": (-n, 0), "연마출고": (-n, n),
            "재입고": (n, -n), "폐기": (-n, 0), "연마폐기": (0, -n)}[row["action"]]


class Store:
    def __init__(self, db, channel, user):
        self.db, self.channel, self.user = db, channel, user
        if channel != "C260701-DI" or not user:
            raise PermissionError("대일전자 회사와 사용자 정보를 확인하세요.")
        self.role = db.scalar(select(access.c.role).where(access.c.CHNL_CD == channel,
                                                           access.c.usr_id == user))
        if self.role not in ("read", "write", "admin"):
            raise PermissionError("대일전자 업무 권한이 없습니다.")
        self._data = {}
        self._options = {}

    def options(self, target):
        if target not in self._options:
            self._options[target] = master_options(self, target)
        return self._options[target]

    def index(self, key):
        if key not in self._data:
            table = tables[key]
            self._data[key] = {r["id"]: dict(r) for r in self.db.execute(
                select(table).where(table.c.CHNL_CD == self.channel)).mappings()}
        return self._data[key]

    def all(self, key):
        return list(self.index(key).values())

    def get(self, key, uid):
        result = self.index(key).get(uid)
        require(result, FORMS[key].title + "에 해당 자료가 없습니다. 다시 조회하세요.")
        return result

    def label(self, key, uid):
        if not uid:
            return ""
        row = self.get(key, uid)
        refs = {f.key: f.ref for f in FORMS[key].fields if f.ref}
        return " · ".join(self.label(refs[k], row[k]) if k in refs else str(row[k])
                          for k in FORMS[key].display)

    def children(self, key, uid):
        if key in ("parts", "partners"):
            code = self.get(key, uid)["code"]
            fields = [("items", "code"), ("products", "code")] if key == "parts" else [
                ("products", "customer"), ("sales_headers", "customer"), ("moves", "customer"), ("purchases", "vendor")]
            for target, field in fields:
                if any(r[field] == code for r in self.all(target)):
                    return FORMS[target].title
        for target, form in FORMS.items():
            for f in form.fields:
                if f.ref == key and any(r[f.key] == uid for r in self.all(target)):
                    return form.title
        return None

    def lock(self):
        if self.db.get_bind().dialect.name == "mssql":
            self.db.execute(text("""DECLARE @r int;
                EXEC @r = sys.sp_getapplock @Resource='DI:workflow:C260701-DI',
                     @LockMode='Exclusive', @LockOwner='Transaction', @LockTimeout=6000;
                IF @r < 0 THROW 51001, N'잠시 후 다시 시도하세요.', 1;"""))
        elif self.db.get_bind().dialect.name == "sqlite":
            conn = self.db.connection()
            if not conn.connection.driver_connection.in_transaction:
                conn.exec_driver_sql("BEGIN IMMEDIATE")
        self._data.clear()
        self._options.clear()

    def change(self, key, action, data, uid=None, version=None, *, batch=False):
        require(key in FORMS, "지원하지 않는 화면입니다.")
        if self.role == "read" or (key == "rules" and self.role != "admin"):
            raise PermissionError("변경 권한이 없습니다.")
        if not batch:
            self.lock()
        require(action in ("create", "update", "delete", "approve", "reject"), "잘못된 동작입니다.")
        require((action == "create" and not uid) or (action != "create" and uid), "대상 ID를 확인하세요.")
        old = self.get(key, uid) if uid else None
        if old:
            require(old["version"] == version, "다른 사용자가 변경했습니다. 다시 조회하세요.")
            if key == "requests":
                require(old["decision"] == "대기" or
                        (old["decision"] == "반려" and action in ("update", "delete")), "이미 결재한 청구입니다.")
                if action in ("update", "delete"):
                    require(old["created_by"] == self.user, "청구자만 수정할 수 있습니다.")
        uid = uid or str(uuid.uuid4())
        table = tables[key]
        condition = (table.c.CHNL_CD == self.channel) & (table.c.id == uid) & (table.c.version == version)
        stamp = now()
        row = None
        if action in ("approve", "reject"):
            require(key == "requests" and old["approver"] == self.user and old["created_by"] != self.user,
                    "지정된 다른 승인자만 결재할 수 있습니다.")
            row = dict(old, decision="승인" if action == "approve" else "반려",
                       decided_at=stamp, decided_by=self.user)
        elif action != "delete":
            row = parse(key, data)
            for f in FORMS[key].fields:
                if f.ref and row[f.key]:
                    self.get(f.ref, row[f.key])
            if old and key in ("parts", "partners", "orders", "machines", "products", "tools", "items", "purchases", "pm"):
                allowed = {"memo", "owner", "name", "threshold", "window", "temp", "vibration",
                           "minimum", "price", "due", "spec", "line", "cycle"}
                if any(row[k] != old[k] and k not in allowed for k in row):
                    require(not self.children(key, uid), "연결 내역이 있는 기준 정보의 핵심 값은 바꿀 수 없습니다.")
            row.update(id=uid, CHNL_CD=self.channel, created_by=old["created_by"] if old else self.user)
            self.prepare(key, row, old)
        else:
            linked = self.children(key, uid)
            require(not linked, f"{linked}에 연결되어 삭제할 수 없습니다.")
        if row:
            row.update(updated_by=self.user, updated_at=stamp, version=(version or 0) + 1 if old else 1)
            self.index(key)[uid] = row
        else:
            self.index(key).pop(uid)
        self.validate(key, row, old)
        try:
            if not old:
                self.db.execute(table.insert().values(**row))
            else:
                stmt = table.update().where(condition).values(**row) if row else table.delete().where(condition)
                require(self.db.execute(stmt).rowcount == 1, "변경 충돌이 발생했습니다. 다시 조회하세요.")
            self.db.execute(audit.insert().values(CHNL_CD=self.channel, id=str(uuid.uuid4()),
                entity=key, record_id=uid, action=action, actor=self.user, changed_at=stamp,
                previous=json.dumps(old, ensure_ascii=False, default=str) if old else None,
                current_value=json.dumps(row, ensure_ascii=False, default=str) if row else None))
            if not batch:
                self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ValueError("중복된 번호 또는 연결된 자료가 있습니다.") from exc
        return uid

    def prepare(self, key, r, old):
        for f in FORMS[key].fields:
            target = lookup(key, f.key)
            if target and target not in ("owner", "approver") and r[f.key] and (not old or old[f.key] != r[f.key]):
                require(any(x["value"] == r[f.key] for x in self.options(target)),
                        f"{target} 기준정보에서 등록된 값을 선택하세요.")
        if r.get("tool"):
            require(self.get("tools", r["tool"])["product"] == r["product"], "선택한 제품의 툴이 아닙니다.")
        if r.get("due"):
            require(r["due"] >= r.get("received", r.get("day", date.min)), "납기일이 기준일보다 빠릅니다.")
        if r.get("lot"):
            order = self.get("orders", r["lot"])
            require(r["day"] >= order["received"], "접수일 또는 지시일 이전입니다.")
            if key in ("runs", "plans", "checks", "completions", "samples", "signals"):
                step = self.get("machines", r["machine"])["stage"] if r.get("machine") else r.get("stage", r.get("process"))
                require(step in order["route"] or (step == "스택" and "CNC" in order["route"]), "작업 경로와 공정이 다릅니다.")
        if "defect" in r:
            require(r["defect"] <= r["qty"], "불량 수량은 검사·투입 수량을 넘을 수 없습니다.")
            if "reason" in r and r["defect"]:
                require(r["reason"], "불량 사유가 필요합니다.")
        if r.get("status") == "완료":
            require(r["action"], "완료 시 조치 내용을 입력하세요.")
        if key == "rates":
            require(not r["end"] or r["end"] >= r["start"], "적용 기간을 확인하세요.")
            for x in self.all(key):
                if x["id"] != r["id"] and all(x[k] == r[k] for k in ("product", "tool", "process")):
                    require((r["end"] or date.max) < x["start"] or (x["end"] or date.max) < r["start"],
                            "동일한 단가의 적용 기간이 겹칩니다.")
        elif key == "orders":
            # 한 수주 행을 여러 LOT로 나눠도 같은 제품이어야 한다.
            if r["order_line"]:
                lines = [x for x in self.all("orders") if x["id"] != r["id"]
                         and x["order_no"] == r["order_no"] and x["order_line"] == r["order_line"]]
                require(all(x["product"] == r["product"] for x in lines),
                        "동일한 수주번호·순번에 다른 제품이 등록되어 있습니다.")
        elif key == "completions":
            if old and all(old[k] == r[k] for k in ("lot", "process", "day")):
                r.update(applied_rate=old["applied_rate"], holes=old["holes"])
            else:
                matches = [x for x in self.all("rates") if x["product"] == order["product"]
                           and x["process"] == r["process"] and x["tool"] in (None, order["tool"])
                           and x["start"] <= r["day"] <= (x["end"] or date.max)]
                require(matches, "작업완료일에 적용 가능한 고객사별 홀 단가가 없습니다.")
                r.update(applied_rate=max(matches, key=lambda x: bool(x["tool"]))["rate"],
                         holes=self.get("tools", order["tool"])["holes"])
        elif key == "runs":
            start, end = interval(r)
            require(start < end, "작업 시간이 0분입니다.")
            for x in self.all(key):
                if x["id"] != r["id"] and x["machine"] == r["machine"]:
                    a, b = interval(x)
                    require(end <= a or b <= start, "동일 설비의 작업시간이 겹칩니다.")
        elif key == "checks":
            require(r["qty"] <= order["qty"], "검사 수량이 지시량을 초과했습니다.")
        elif key == "finals":
            require(r["qty"] == order["qty"], "LOT 전체 수량으로 검사하세요.")
            require(r["result"] != "합격" or r["defect"] == 0, "불량이 남은 LOT는 합격할 수 없습니다.")
        elif key == "requests":
            require(self.get("items", r["item"])["kind"] != "원판사급", "사급 원판은 별도 수불로 등록하세요.")
            rules = [x for x in self.all("rules") if x["minimum"] <= r["qty"] * r["price"]]
            require(rules, "해당 금액에 적용할 결재 기준이 없습니다.")
            approver = max(rules, key=lambda x: x["minimum"])["approver"]
            require(approver != self.user, "본인 청구를 승인할 수 없습니다. 다른 승인자를 지정하세요.")
            r.update(approver=approver, decision="대기", decided_by=None, decided_at=None)
        elif key == "rules":
            require(self.db.scalar(select(access.c.role).where(access.c.CHNL_CD == self.channel,
                    access.c.usr_id == r["approver"])) in ("admin", "write"), "승인자 권한을 확인하세요.")
        elif key == "purchases":
            req = self.get("requests", r["request"])
            require(not any(x["request"] == r["request"] and x["id"] != r["id"]
                            for x in self.all(key)), "이미 발주한 청구입니다.")
            require(req["decision"] == "승인" and req["day"] <= r["day"], "승인된 청구의 청구일 이후로 등록하세요.")
        elif key == "replacement":
            require(self.get("items", r["item"])["kind"] == "스페어", "교체 품목은 스페어여야 합니다.")
        elif key == "moves":
            kind = self.get("items", r["item"])["kind"]
            if r["action"] in ("연마출고", "재입고", "연마폐기"):
                require(kind == "비트", "비트만 연마를 관리합니다.")
            if kind == "원판사급":
                require(r["customer"] and not r["purchase"], "원판사급은 발주번호 없이 고객사를 입력하세요.")
                if r["lot"]:
                    require(r["customer"] == self.get("products", order["product"])["customer"], "LOT 고객사가 다릅니다.")
                if r["action"] == "사용":
                    require(r["deduct"] is not None, "사급 사용분의 정산 차감액이 필요합니다.")
            else:
                require(not r["customer"], "사급 고객사는 원판사급에만 입력하세요.")
            require(not r["deduct"] or (r["action"] == "사용" and kind == "원판사급"), "사급 사용분만 차감할 수 있습니다.")
            if r["purchase"]:
                po = self.get("purchases", r["purchase"])
                require(r["action"] == "입고" and self.get("requests", po["request"])["item"] == r["item"],
                        "발주 품목과 입고 품목을 확인하세요.")
        elif key == "signals":
            require(r["event"] != "오류" or r["error_code"], "오류코드를 입력하세요.")
            require(r["event"] != "센서" or r["temp"] is not None or r["vibration"] is not None or r["door"] != "미수집",
                    "하나 이상의 센서값을 입력하세요.")
        elif key == "samples":
            require(r["low"] < r["high"], "규격 하한이 상한보다 작아야 합니다.")


    def validate(self, key, row, old):
        affected = [r for r in (row, old) if r]
        if key == "completions" and old:
            from .collections_api import validate_balances
            validate_balances(self)
        if key in ("plans", "completions", "finals", "shipments", "runs"):
            for lot_id in {r["lot"] for r in affected}:
                order = self.get("orders", lot_id)
                def related(name):
                    return [r for r in self.all(name) if r["lot"] == lot_id]
                for name in ("plans", "completions", "runs"):
                    sums = {}
                    for x in related(name):
                        step = x.get("process") or self.get("machines", x["machine"])["stage"]
                        sums[step] = sums.get(step, 0) + x["qty"] - x.get("defect", 0)
                        require(sums[step] <= order["qty"], f"{step} 공정의 지시 수량을 초과했습니다.")
                runs = related("runs")
                def finished(step, day):
                    return sum(x["qty"] - x["defect"] for x in runs if x["end_time"]
                               and interval(x)[1].date() <= day and self.get("machines", x["machine"])["stage"] == step)

                sales = related("completions")
                for step, d in {(x["process"], x["day"]) for x in sales}:
                    booked = sum(x["qty"] for x in sales if x["process"] == step and x["day"] <= d)
                    require(booked <= finished(step, d), f"{step} 완료일 기준 생산 양품보다 매출 수량이 많습니다.")
                finals = related("finals")
                passed = [x for x in finals if x["result"] == "합격"]
                require(len(passed) <= 1, "이미 합격한 LOT입니다.")
                for inspection in finals:
                    for step in order["route"].split(" → "):
                        require(finished(step, inspection["day"]) >= order["qty"],
                                f"{step} 공정의 생산 완료 양품이 부족합니다. 실적현황을 확인하세요.")
                    require(all(x["end_time"] and interval(x)[1].date() <= inspection["day"] for x in runs),
                            "검사일 이후 또는 작업 중인 실적이 있습니다.")
                if passed:
                    require(all(x["day"] <= passed[0]["day"] for x in finals), "합격 이후에 불합격을 등록할 수 없습니다.")
                    if key == "finals" and row and not old:
                        require(row["result"] == "합격", "이미 합격한 LOT입니다.")
                shipped = related("shipments")
                if shipped:
                    require(passed and all(x["day"] >= passed[0]["day"] for x in shipped), "출하검사 합격 후 출하할 수 있습니다.")
                    require(sum(x["qty"] for x in shipped) <= order["qty"], "출하량이 지시 수량보다 큽니다.")
        if key in ("incoming", "moves"):
            for po_id in {r["purchase"] for r in affected if r["purchase"]}:
                po = self.get("purchases", po_id)
                req = self.get("requests", po["request"])
                checks = [x for x in self.all("incoming") if x["purchase"] == po_id]
                receipts = [x for x in self.all("moves") if x["purchase"] == po_id]
                require(all(x["qty"] <= req["qty"] for x in checks) and
                        sum(x["qty"] - x["defect"] for x in checks) <= req["qty"],
                        "검사 수량 또는 누적 합격 수량이 발주 수량보다 많습니다.")
                require(all(x["day"] >= po["day"] for x in checks), "발주일 이전에 검사할 수 없습니다.")
                for d in {x["day"] for x in receipts}:
                    require(sum(x["qty"] for x in receipts if x["day"] <= d)
                            <= sum(x["qty"] - x["defect"] for x in checks if x["day"] <= d),
                            "입고일 기준 수입검사 합격 수량을 초과했습니다.")
        if key in ("moves", "replacement"):
            from collections import defaultdict
            balances = defaultdict(int)
            for x in sorted(stock_events(self), key=stock_order):
                for i, n in enumerate(delta(x)):
                    pos = x["item"], x.get("customer"), i
                    balances[pos] += n
                    require(balances[pos] >= 0, f"{x['day']} 기준 " + ("연마 중" if i else "가용") + " 재고가 부족합니다.")


def stock_order(x):
    # 일자별 원장. 같은 날의 입고, 연마 출고, 재입고를 소비보다 먼저 반영한다.
    return x["day"], {"입고": 0, "연마출고": 1, "재입고": 2}.get(x["action"], 3), x["id"]
