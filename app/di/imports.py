"""대량 등록. 화면 필드명으로 된 UTF-8 CSV를 검증하고 전부 성공한 경우에만 확정한다."""
import csv
import io
from .catalog import FORMS
from .service import require

BULK = {"capacity", "products", "machines", "signals", "items", "tools", "rates", "samples"}


def load_file(store, key, data):
    require(key in BULK, "일괄 등록 대상이 아닙니다.")
    form = FORMS[key]
    stream = io.StringIO(data.removeprefix("\ufeff"), newline="")
    reader = csv.DictReader(stream, strict=True)
    header = reader.fieldnames or []
    require(len(set(header)) == len(header) and set(header) == {f.label for f in form.fields},
            "화면에서 받은 양식의 열 이름을 그대로 사용하세요.")
    store.lock()
    refs = {}
    for f in form.fields:
        if f.ref:
            index = {}
            for x in store.all(f.ref):
                if f.ref == "tools":
                    value = (x["product"], x["tool_no"] + " · " + x["layer"])
                else:
                    value = x["lot_no"] if f.ref == "orders" else x["code"]
                index[value] = x["id"]
            refs[f.ref] = index
    count = 0
    try:
        for raw in reader:
            require(count < 500, "한 번에 500행까지 등록할 수 있습니다.")
            require(None not in raw and None not in raw.values(), "열 수를 확인하세요.")
            values = {}
            for f in form.fields:
                value = raw[f.label].strip()
                if value and f.ref:
                    code = (values["product"], value.upper()) if f.ref == "tools" else value.upper()
                    value = refs[f.ref].get(code)
                    require(value, f"{f.label} 기준 정보를 찾을 수 없습니다.")
                values[f.key] = value or f.default
            store.change(key, "create", values, batch=True)
            count += 1
        require(count, "등록할 데이터가 없습니다.")
        store.db.commit()
    except (csv.Error, ValueError) as exc:
        store.db.rollback()
        store._data.clear()
        raise ValueError(f"{reader.line_num}행에서 중단했습니다. 전체 취소됨. {exc}") from exc
    return count
