"""기존 MES DB 객체에 의존하지 않는 DI 전용 확장. python -m app.di.schema 로 DDL 생성."""
from sqlalchemy import (MetaData, Table, Column, Unicode, Integer, Numeric, Date,
                        DateTime, UniqueConstraint, ForeignKeyConstraint, Index)
from sqlalchemy.dialects import mssql
from sqlalchemy.schema import CreateTable, CreateIndex
from .catalog import FORMS

metadata = MetaData()
tables = {}
types = {"date": Date(), "count": Integer(), "integer": Integer(),
         "money": Numeric(19, 6), "positive": Numeric(19, 6), "signed": Numeric(19, 6),
         "ref": Unicode(36), "time": Unicode(5), "choice": Unicode(40)}
extra = {
    "completions": {"applied_rate": Numeric(19, 6), "holes": Integer()},
    "requests": {"approver": Unicode(64), "decision": Unicode(16),
                 "decided_by": Unicode(64), "decided_at": DateTime()},
}
for key, form in FORMS.items():
    cols = [Column("CHNL_CD", Unicode(24), primary_key=True), Column("id", Unicode(36), primary_key=True),
            Column("version", Integer, nullable=False), Column("created_by", Unicode(64), nullable=False),
            Column("updated_by", Unicode(64), nullable=False), Column("updated_at", DateTime, nullable=False)]
    for f in form.fields:
        length = 500 if f.key in {"memo", "issue", "action", "caution", "reason"} else 80
        cols.append(Column(f.key, types.get(f.kind, Unicode(length)), nullable=not f.required))
        if f.ref:
            cols.append(ForeignKeyConstraint(["CHNL_CD", f.key],
                [f"TB_DI_{f.ref.upper()}.CHNL_CD", f"TB_DI_{f.ref.upper()}.id"]))
    for name, typ in extra.get(key, {}).items():
        cols.append(Column(name, typ, nullable=name in {"decided_at", "decided_by"}))
    if form.unique:
        cols.append(UniqueConstraint("CHNL_CD", *form.unique))
    table = tables[key] = Table("TB_DI_" + key.upper(), metadata, *cols)
    for f in form.fields:
        if f.ref or f.key == "day":
            Index(f"IX_DI_{key}_{f.key}", table.c.CHNL_CD, table.c[f.key])

access = Table("TB_DI_ACCESS", metadata,
    Column("CHNL_CD", Unicode(24), primary_key=True), Column("usr_id", Unicode(64), primary_key=True),
    Column("role", Unicode(16), nullable=False))
audit = Table("TB_DI_AUDIT", metadata,
    Column("CHNL_CD", Unicode(24), primary_key=True), Column("id", Unicode(36), primary_key=True),
    Column("entity", Unicode(40), nullable=False), Column("record_id", Unicode(36), nullable=False),
    Column("action", Unicode(16), nullable=False), Column("actor", Unicode(64), nullable=False),
    Column("changed_at", DateTime, nullable=False), Column("previous", Unicode(None)),
    Column("current_value", Unicode(None)))


receipts = Table("TB_DI_RECEIPTS", metadata,
    Column("CHNL_CD", Unicode(24), primary_key=True),
    Column("number", Unicode(36), primary_key=True),
    Column("customer", Unicode(80), nullable=False),
    Column("day", Date, nullable=False),
    Column("version", Integer, nullable=False),
    Column("attributes", Unicode(None), nullable=False))
allocations = Table("TB_DI_ALLOCATIONS", metadata,
    Column("CHNL_CD", Unicode(24), primary_key=True),
    Column("number", Unicode(36), primary_key=True),
    Column("header", Unicode(36), primary_key=True),
    Column("paid", Numeric(19, 3), nullable=False),
    Column("discount", Numeric(19, 3), nullable=False),
    Column("remark", Unicode(500)),
    ForeignKeyConstraint(["CHNL_CD", "number"], [receipts.c.CHNL_CD, receipts.c.number]),
    ForeignKeyConstraint(["CHNL_CD", "header"], [tables["sales_headers"].c.CHNL_CD, tables["sales_headers"].c.id]))


def ddl():
    dialect = mssql.dialect()
    dialect.server_version_info = (15, 0)  # SQL Server 2019 이상, 날짜는 DATE로 생성
    parts = ["-- DI 전용 신규 객체. 접속 DB와 권한을 검토한 후 적용. 기존 객체가 있으면 중단.",
             "SET XACT_ABORT ON;", "IF DB_NAME() <> N'DB_DI' THROW 51000, N'DB_DI only', 1;",
             "BEGIN TRANSACTION;"]
    for t in metadata.sorted_tables:
        for cmd in [CreateTable(t), *(CreateIndex(i) for i in sorted(t.indexes, key=lambda x: x.name))]:
            parts.append("\n".join(line.rstrip() for line in str(cmd.compile(dialect=dialect)).strip().splitlines()) + ";")
    return "\n\n".join(parts + ["COMMIT TRANSACTION;\n"])


if __name__ == "__main__":
    from pathlib import Path
    (Path(__file__).resolve().parents[2] / "sql" / "di_extension.sql").write_text(ddl(), encoding="utf-8")
