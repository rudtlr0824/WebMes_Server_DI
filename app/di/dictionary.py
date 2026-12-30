"""python -m app.di.dictionary 로 현장 검토용 항목표를 다시 만든다."""
from pathlib import Path
from sqlalchemy.dialects import mssql
from .catalog import FORMS
from .schema import tables, extra
from .imports import BULK
from .views import REPORTS, PAGES


def dictionary():
    dialect = mssql.dialect()
    dialect.server_version_info = (15, 0)
    lines = [
        "# 대일전자 MES 입력 항목 및 조회 열 검토표",
        "",
        "2·3차 회의록에서 요청한 부서별 화면 검토에 사용한다. 항목은 현재 구현 기준이며 최종 확정값은 아니다.",
        "공통 항목은 회사코드, 내부 ID, 버전, 최초 등록자, 최근 수정자, 최근 수정 시각이다. 참조 열에는 선택한 자료의 회사별 내부 ID를 저장한다.",
        "",
        "## 입력 화면",
    ]
    for key, form in FORMS.items():
        table = tables[key]
        lines.extend(["", "### " + form.title, "", f"전용 테이블 `{table.name}`"])
        if form.unique:
            labels = [f.label for f in form.fields if f.key in form.unique]
            lines.append("\n회사 안에서 중복될 수 없는 조합은 " + " + ".join(labels) + "이다.")
        if key in BULK:
            lines.append("\nCSV 일괄 등록을 지원한다.")
        if form.note:
            lines.append("\n" + form.note)
        lines.extend(["", "| 입력 항목 | 필수 | 선택 항목 또는 기준 | DB 열 | SQL 형식 |",
                      "| --- | --- | --- | --- | --- |"])
        for f in form.fields:
            source = FORMS[f.ref].title if f.ref else " / ".join(f.choices)
            source = {("sales_headers","code"): "서버 자동 발급", ("sales_lines","seq"): "행별 자동 부여",
                      ("orders","lot_no"): "생략 시 자동 발급", ("orders","order_no"): "수주에서 선택, 독립 생산계획은 빈 값",
                      ("orders","order_line"): "선택한 상세의 순번"}.get((key,f.key),source)
            source = source or {"count":"양의 정수", "positive":"양수", "integer":"0 이상 정수",
                                "money":"0 이상", "signed":"음수 허용", "time":"HH:mm",
                                "date":"YYYY-MM-DD"}.get(f.kind, "자유 입력")
            typ = table.c[f.key].type.compile(dialect=dialect)
            lines.append(f"| {f.label} | {'필수' if f.required else '선택'} | {source} | `{f.key}` | {typ} |")
        if key in extra:
            lines.append("\n서버가 별도로 기록하는 열　" + " · ".join(extra[key]))
    lines.extend(["", "## 조회·집계 화면", ""])
    for key, (title, columns, note, chart, _) in REPORTS.items():
        owners = [page for page, sheets in PAGES.items() if key in sheets.split()]
        lines.extend([f"### {title}", "", " · ".join(columns), ""])
        if note:
            lines.extend([note, ""])
        if chart:
            lines.extend(["차트 축　" + " / ".join(chart), ""])
        lines.extend(["조회 API　" + " · ".join(f"`GET /di/{page}?sheet={key}`" for page in owners), ""])
    return "\n".join(lines)


if __name__ == "__main__":
    (Path(__file__).resolve().parents[2] / "docs" / "di-fields.md").write_text(dictionary(), encoding="utf-8")
