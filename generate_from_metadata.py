"""
✅ generate_from_metadata.py
metadata.json → SQLAlchemy ORM + Schema + Service + Router 자동 생성기
------------------------------------------------------------
예시 실행:
    python generate_from_metadata.py metadata/coffee_meta.json
------------------------------------------------------------
출력:
    app/models/{table}_model.py
    app/schemas/{table}_schema.py
    app/services/{table}_service.py
    app/routers/{table}_router.py
"""

import os
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
APP_DIR = BASE_DIR / "app"

# ✅ 하위 폴더 보장
for folder in ["models", "schemas", "services", "routers"]:
    (APP_DIR / folder).mkdir(parents=True, exist_ok=True)


def to_camel_case(snake_str: str) -> str:
    return ''.join(word.capitalize() for word in snake_str.split('_'))


def generate_from_metadata(meta_path: str):
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    table_name = meta["table_name"]
    class_name = to_camel_case(table_name)
    schema_name = meta.get("schema", "dbo")
    procedures = meta.get("procedures", {})

    # === 1️⃣ MODEL 생성 ===
    model_lines = [
        "from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, func",
        "from app.database import Base",
        "",
        f"class {class_name}(Base):",
        f"    __tablename__ = '{table_name}'",
        f"    __table_args__ = {{'schema': '{schema_name}'}}",
        ""
    ]

    for col in meta["columns"]:
        col_name = col["name"]
        col_type = col["type"].lower()
        nullable = col.get("nullable", True)
        pk = col.get("primary_key", False)
        autoinc = col.get("autoincrement", False)

        # SQL → SQLAlchemy 타입 매핑
        if "int" in col_type:
            dtype = "Integer"
        elif "char" in col_type or "text" in col_type:
            size = ''.join([c for c in col_type if c.isdigit()])
            dtype = f"String({size})" if size else "String"
        elif "datetime" in col_type or "timestamp" in col_type:
            dtype = "DateTime"
        elif "float" in col_type or "decimal" in col_type:
            dtype = "Float"
        elif "bit" in col_type or "bool" in col_type:
            dtype = "Boolean"
        else:
            dtype = "String"

        # 컬럼 정의
        line = f"    {col_name} = Column({dtype}, "
        if pk:
            line += "primary_key=True, "
        if autoinc:
            line += "autoincrement=True, "
        line += f"nullable={'True' if nullable else 'False'})"
        model_lines.append(line)

    (APP_DIR / "models" / f"{table_name}_model.py").write_text("\n".join(model_lines), encoding="utf-8")

    # === 2️⃣ SCHEMA 생성 ===
    schema_lines = [
        "from pydantic import BaseModel",
        "from typing import Optional",
        "from datetime import datetime",
        "",
        f"class {class_name}Base(BaseModel):"
    ]

    for col in meta["columns"]:
        if col.get("primary_key"):
            continue
        name = col["name"]
        type_ = col["type"].lower()

        # SQL → Python 타입 매핑
        if "int" in type_:
            py_type = "int"
        elif "float" in type_ or "decimal" in type_:
            py_type = "float"
        elif "datetime" in type_:
            py_type = "datetime"
        elif "bit" in type_ or "bool" in type_:
            py_type = "bool"
        else:
            py_type = "str"

        schema_lines.append(f"    {name}: Optional[{py_type}] = None")

    schema_lines += [
        "",
        f"class {class_name}Create({class_name}Base):",
        "    pass",
        "",
        f"class {class_name}Update({class_name}Base):",
        "    id: int",
        "",
        f"class {class_name}Out({class_name}Base):",
        "    id: int",
        "    created_at: Optional[datetime] = None",
        "",
        "    class Config:",
        "        orm_mode = True"
    ]

    (APP_DIR / "schemas" / f"{table_name}_schema.py").write_text("\n".join(schema_lines), encoding="utf-8")

    # === 3️⃣ SERVICE 생성 ===
    service_lines = [
        "from sqlalchemy.orm import Session",
        "from sqlalchemy import text",
        f"from app.models.{table_name}_model import {class_name}",
        f"from app.schemas.{table_name}_schema import *",
        "",
    ]

    if procedures:
        # 저장 프로시저 기반
        service_lines += [
            f"def get_all(db: Session):",
            f"    result = db.execute(text('EXEC {procedures.get('get_all', f'PRC_{table_name.upper()}_GET_ALL')}'))",
            "    return result.fetchall()",
            "",
            f"def get_by_id(db: Session, id: int):",
            f"    result = db.execute(text('EXEC {procedures.get('get_by_id', f'PRC_{table_name.upper()}_GET_BY_ID')} :id'), {{'id': id}})",
            "    return result.fetchone()",
            "",
            f"def create(db: Session, item: {class_name}Create):",
            f"    params = item.dict()",
            f"    db.execute(text('EXEC {procedures.get('create', f'PRC_{table_name.upper()}_INSERT')}'), params)",
            "    db.commit()",
            "",
            f"def update(db: Session, item: {class_name}Update):",
            f"    params = item.dict()",
            f"    db.execute(text('EXEC {procedures.get('update', f'PRC_{table_name.upper()}_UPDATE')}'), params)",
            "    db.commit()",
            "",
            f"def delete(db: Session, id: int):",
            f"    db.execute(text('EXEC {procedures.get('delete', f'PRC_{table_name.upper()}_DELETE')} :id'), {{'id': id}})",
            "    db.commit()",
        ]
    else:
        # ORM 기반 CRUD
        service_lines += [
            f"def get_all(db: Session):",
            f"    return db.query({class_name}).all()",
            "",
            f"def get_by_id(db: Session, id: int):",
            f"    return db.query({class_name}).filter({class_name}.id == id).first()",
            "",
            f"def create(db: Session, item: {class_name}Create):",
            f"    obj = {class_name}(**item.dict())",
            "    db.add(obj)",
            "    db.commit()",
            "    db.refresh(obj)",
            "    return obj",
            "",
            f"def update(db: Session, item: {class_name}Update):",
            f"    obj = db.query({class_name}).filter({class_name}.id == item.id).first()",
            "    if not obj: return None",
            "    for k, v in item.dict().items():",
            "        setattr(obj, k, v)",
            "    db.commit()",
            "    db.refresh(obj)",
            "    return obj",
            "",
            f"def delete(db: Session, id: int):",
            f"    obj = db.query({class_name}).filter({class_name}.id == id).first()",
            "    if obj:",
            "        db.delete(obj)",
            "        db.commit()",
        ]

    (APP_DIR / "services" / f"{table_name}_service.py").write_text("\n".join(service_lines), encoding="utf-8")

    # === 4️⃣ ROUTER 생성 ===
    router_lines = [
        "from fastapi import APIRouter, Depends, HTTPException",
        "from sqlalchemy.orm import Session",
        "from app.database import get_db",
        f"from app.services import {table_name}_service",
        f"from app.schemas.{table_name}_schema import *",
        "",
        f"router = APIRouter(prefix='/{table_name}', tags=['{class_name}'])",
        "",
        f"@router.get('/', response_model=list[{class_name}Out])",
        f"def get_all(db: Session = Depends(get_db)):",
        f"    return {table_name}_service.get_all(db)",
        "",
        f"@router.get('/{{id}}', response_model={class_name}Out)",
        f"def get_by_id(id: int, db: Session = Depends(get_db)):",
        f"    data = {table_name}_service.get_by_id(db, id)",
        "    if not data:",
        "        raise HTTPException(status_code=404, detail='Not found')",
        "    return data",
        "",
        f"@router.post('/', status_code=201)",
        f"def create(item: {class_name}Create, db: Session = Depends(get_db)):",
        f"    {table_name}_service.create(db, item)",
        "    return {'message': 'Created successfully'}",
        "",
        f"@router.put('/', status_code=200)",
        f"def update(item: {class_name}Update, db: Session = Depends(get_db)):",
        f"    res = {table_name}_service.update(db, item)",
        "    if not res:",
        "        raise HTTPException(status_code=404, detail='Not found')",
        "    return {'message': 'Updated successfully'}",
        "",
        f"@router.delete('/{{id}}', status_code=200)",
        f"def delete(id: int, db: Session = Depends(get_db)):",
        f"    {table_name}_service.delete(db, id)",
        "    return {'message': 'Deleted successfully'}",
    ]

    (APP_DIR / "routers" / f"{table_name}_router.py").write_text("\n".join(router_lines), encoding="utf-8")

    print(f"✅ Generated all modules for '{table_name}' successfully!")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ metadata JSON 파일 경로를 인자로 지정하세요.")
        print("예: python generate_from_metadata.py metadata/coffee_meta.json")
        sys.exit(1)

    meta_file = sys.argv[1]
    generate_from_metadata(meta_file)
