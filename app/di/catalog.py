"""화면 입력 계약과 전용 테이블 명세. 외래키는 회사와 레코드 ID의 조합이다."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    kind: str = "text"
    required: bool = True
    choices: tuple = ()
    ref: str = ""
    default: str = ""


def text(key, label, required=True):
    return Field(key, label, required=required)


def number(key, label, kind="positive", required=True, default=""):
    return Field(key, label, kind, required, default=default)


def choice(key, label, *values):
    return Field(key, label, "choice", choices=values, default=values[0])


def ref(key, label, target, required=True):
    return Field(key, label, "ref", required, ref=target)


def day(key="day", label="기준일", required=True):
    return Field(key, label, "date", required)


def count(key="qty", label="수량"):
    return number(key, label, "count")


def amount(key, label):
    return number(key, label, "money")


@dataclass(frozen=True)
class Form:
    title: str
    fields: tuple
    display: tuple
    unique: tuple
    note: str


FORMS = {}


def form(key, title, fields, display, unique="", note=""):
    FORMS[key] = Form(title, tuple(fields) + (text("memo", "비고", False),),
                      tuple(display.split()), tuple(unique.split()), note)


machine = ref("machine", "설비", "machines")
lot = ref("lot", "LOT / 수주", "orders")
product = ref("product", "제품", "products")
tool = ref("tool", "툴 번호 / 레이어", "tools")
item = ref("item", "품목", "items")
customer = text("customer", "고객사 코드")
process = choice("process", "가공 구분", "CNC", "UV", "CO₂")
stage = choice("stage", "공정", "스택", "CNC", "UV", "CO₂")
status = choice("status", "진행 상태", "접수", "조치 중", "완료")
owner = text("owner", "담당자")
defect = number("defect", "불량 수량", "integer", default="0")
check = choice("result", "판정", "합격", "불합격")
reason = text("reason", "불량 사유", False)
code = text("code", "코드")
name = text("name", "명칭")
due = day("due", "납기일")
price = amount("price", "단가 (원)")

form("parts", "품목마스터관리", [
    text("code", "품목코드"), text("name", "품목명"), text("spec", "규격", False), text("unit", "단위"),
    choice("kind", "용도", "제품", "자재", "공용")], "code name", "code",
    "여기서 품목을 먼저 등록하세요. 제품등록관리와 원판·부자재·스페어에서 용도에 맞는 품목을 선택할 수 있습니다.")
form("partners", "거래처관리", [
    text("code", "거래처 코드"), text("name", "거래처명"), choice("kind", "구분", "고객사", "공급사", "공용")],
    "code name", "code", "고객사는 제품과 사급 원판, 공급사는 발주서에서 선택합니다.")
form("utilities", "공장설비 유틸리티 보유현황", [
    code, name, text("plant", "공장 / 위치"), text("capacity", "용량 / 규격"),
    count("qty", "보유 대수"), day("installed", "설치일", False), owner,
    choice("state", "상태", "사용", "점검", "중지")], "code name", "code")
form("machines", "설비·알람 기준", [
    code, name, stage, text("line", "라인"), count("threshold", "반복 알람 횟수"),
    count("window", "감시 구간 (분)"), number("temp", "온도 상한 (℃)", "signed", False),
    number("vibration", "진동 상한 (mm/s)", "positive", False)], "code name stage", "code",
    "반복 횟수와 시간은 설비별로 정합니다. 수집하지 않는 센서의 상한은 비워 둡니다.")
form("products", "제품등록관리", [
    code, name, customer, choice("series", "KPI 분류", "기타", "B1", "B2", "Laser CO₂"),
    number("area", "장당 면적 (㎡)"), text("spec", "규격", False)], "code name customer", "code",
    "품목과 고객사를 선택하세요. 신규 품목은 품목마스터관리에서 등록합니다. 제품 행을 선택하면 아래에서 툴과 설비별 생산능력을 관리할 수 있습니다.")
form("tools", "제품별 툴 정보", [
    product, text("tool_no", "툴 번호"), text("layer", "레이어"),
    number("diameter", "주경 (mm)"), count("holes", "장당 홀 수")],
    "tool_no layer", "product tool_no layer", "제품 안에서 툴 번호와 레이어를 함께 구분합니다.")
form("capacity", "제품별 설비 생산능력", [
    product, machine, number("speed", "시간당 처리량 (장)")], "product machine", "product machine")
form("rates", "고객사별 홀 단가등록", [
    product, ref("tool", "툴 / 레이어별 예외", "tools", False), process,
    day("start", "적용 시작일"), day("end", "적용 종료일", False), number("rate", "홀 단가 (원)")],
    "product process start", note="고객사는 제품 기준입니다. 해당 기간에 툴별 단가가 있으면 기본 단가보다 우선 적용합니다.")
form("sales_headers", "수주등록(대일) 마스터", [
    text("code", "수주번호"), customer, day("day", "수주 접수일"), due, owner], "code customer", "code")
form("sales_lines", "수주 상세", [
    ref("header", "수주번호", "sales_headers"), count("seq", "수주 순번"), product,
    count("qty", "수주 수량 (장)"), due], "header seq", "header seq")
form("orders", "작업지시등록(주문)", [
    text("lot_no", "LOT 번호"), text("order_no", "수주번호"), number("order_line", "수주 순번", "count", False), product, tool,
    day("received", "수주 접수일"), due, count("qty", "지시 수량 (장)"),
    choice("route", "작업 경로", "CNC", "UV", "CO₂", "CNC → UV", "CNC → CO₂"), owner],
    "lot_no order_no", "lot_no", "추가에서 수주번호와 상세 행을 선택하세요. 미지시 잔량 안에서 LOT를 나누어 발행하고 실적등록으로 바로 진행합니다.")
form("plans", "이전 설비 배정 이력", [
    lot, day("day", "계획일"), machine, count("qty", "배정 수량"), owner],
    "lot day machine", "lot day machine", "변경 전 자료 보존용입니다. 생산계획은 수주번호가 없는 독립 작업지시로 저장됩니다.")
form("pcb", "PCB공정관리", [
    product, stage, count("sequence", "공정 순서"), text("spec", "작업 기준"),
    text("caution", "주의사항", False)], "product stage", "product stage",
    "표준 순서는 작업 참고용입니다. 앞 공정의 실적 입력이 늦어도 뒤 공정을 등록할 수 있습니다.")
form("runs", "실적등록", [
    lot, machine, day("day", "작업일"), Field("start_time", "시작 시각", "time"),
    Field("end_time", "종료 시각", "time", False), count("qty", "투입량 (장)"), defect, owner],
    "lot day machine", note="주문 또는 생산계획에서 발행한 LOT를 선택하세요. 종료 시각을 비우면 작업 중입니다. 종료가 시작보다 이르면 익일 종료입니다. 작업완료 매출은 별도 등록합니다.")
form("completions", "작업완료 매출", [
    lot, process, day("day", "작업완료일"), count("qty", "완료량 (장)")],
    "lot process day", note="완료일의 단가와 장당 홀 수를 보존합니다. 실적 합계를 자동으로 매출 처리하지 않습니다.")
form("checks", "공정검사", [
    lot, day("day", "검사일"), choice("kind", "검사 종류", "자주검사", "작업검사"), stage,
    count("qty", "검사 수량"), defect, reason, owner], "lot day")
form("finals", "출하검사", [lot, day("day", "검사일"), count("qty", "검사 수량"),
    defect, check, reason, owner], "lot day result",
    note="LOT 전체 합격 시 완제품으로 전환합니다. 불합격은 재검사 전까지 재공입니다.")
form("shipments", "출하등록", [
    lot, day("day", "출하일"), text("delivery", "출하번호"), count("qty", "출하량 (장)")],
    "delivery lot", "delivery", "수주 및 출하검사 합격이 필요합니다. 분할 출하의 납기는 최종 출하일로 계산합니다.")

form("items", "원판·부자재·스페어", [
    code, name, choice("kind", "자재 구분", "비트", "부자재", "원판", "원판사급", "스페어", "설비", "비품"),
    text("unit", "단위"), text("spec", "규격 / 직경", False), price,
    number("minimum", "안전 재고", "integer", default="0")], "code name kind", "code")
form("rules", "금액별 결재 기준", [
    amount("minimum", "시작 금액 (원)"), text("approver", "승인자 ID")],
    "minimum approver", "minimum", "청구액 이하의 기준 중 가장 큰 금액을 적용합니다. 최소 구간은 0원부터 등록하세요.")
form("requests", "부자재 청구", [
    text("code", "청구번호"), day("day", "청구일"), item, count(), price,
    text("team", "요청 부서"), due], "code team", "code")
form("purchases", "부자재 발주서등록", [
    text("code", "발주번호"), ref("request", "승인 청구", "requests"),
    day("day", "발주일"), text("vendor", "공급사"), due], "code vendor", "code",
    "청구 승인 후 한 건씩 발주합니다. 입고는 발주 수량 한도 안에서 여러 번 가능합니다.")
form("incoming", "수입검사", [
    ref("purchase", "발주번호", "purchases"), day("day", "검사일"), count("qty", "검사 수량"),
    defect, reason, owner], "purchase day")
form("moves", "자재 수불등록", [
    day("day", "수불일"), item, choice("action", "유형", "입고", "사용", "연마출고", "재입고", "폐기", "연마폐기"),
    count(), ref("purchase", "발주번호", "purchases", False),
    ref("lot", "사용 LOT", "orders", False), text("customer", "사급 고객사", False),
    number("deduct", "사급 차감액 (원)", "money", False)],
    "day item action", note="비트는 연마 중 수량을 따로 추적합니다. 원판사급은 고객사별로 관리하고 사용분 차감액만 정산합니다.")

form("signals", "설비 로그", [
    machine, day("day", "발생일"), Field("clock", "발생 시각", "time"),
    choice("event", "이벤트", "가동", "정지", "비트파손", "오류", "센서"),
    text("error_code", "오류코드", False), ref("lot", "LOT", "orders", False),
    number("temp", "온도 (℃)", "signed", False), number("vibration", "진동 (mm/s)", "money", False),
    choice("door", "도어", "미수집", "열림", "닫힘")], "machine day clock", "machine day clock event",
    "설비 원천 로그를 확인한 뒤 입력합니다. 미수집 신호는 정상으로 간주하지 않습니다.")
form("pm", "설비목표 PM관리", [
    machine, text("task", "예방정비 항목"), count("cycle", "주기 (일)"),
    day("day", "최초 예정일"), owner], "machine task", "machine task")
form("maintenance", "설비 정기 점검관리", [
    ref("pm", "정비 계획", "pm"), day("day", "점검일"),
    choice("result", "점검 결과", "정상", "조치 필요", "조치 완료"), owner,
    text("action", "점검·조치 내용")], "pm day", "pm day")
form("replacement", "설비 부속 교체 관리", [
    machine, day("day", "교체일"), item, count(), text("reason", "교체 사유"), owner],
    "machine day", note="스페어만 선택할 수 있습니다. 교체 수량은 재고에서 한 번만 차감합니다.")
form("tf", "설비관리 개선 TF LIST", [
    machine, text("task", "개선 과제"), day("day", "등록일"), owner, due, status,
    text("action", "개선 결과", False)], "task")
form("gauges", "계측기검교정관리", [
    code, name, day("day", "교정일"), count("cycle", "주기 (일)"),
    check, text("cert", "성적서 번호"), owner], "code name", "code day")
form("complaints", "고객 불만 현황", [
    lot, day("day", "접수일"), choice("kind", "유형", "가공", "치수", "외관", "수량", "납기", "기타"),
    count("qty", "불만 수량"), amount("cost", "클레임 금액 (원)"),
    text("issue", "접수 내용"), owner, status, text("action", "재발 방지 대책", False)],
    "lot day kind")
form("samples", "SPC데이터 통합", [
    lot, machine, day("day", "측정일"), Field("clock", "측정 시각", "time"),
    text("feature", "측정 항목"), text("unit", "단위"),
    number("low", "규격 하한", "signed"), number("high", "규격 상한", "signed"),
    number("value", "측정값", "signed")], "lot feature day")
