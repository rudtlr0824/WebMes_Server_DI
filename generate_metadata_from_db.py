"""
✅ generate_metadata_from_db.py
MSSQL → metadata JSON 자동 추출기
------------------------------------------------------------
예시 실행:
    python generate_metadata_from_db.py coffee
------------------------------------------------------------
결과:
    metadata/coffee_meta.json 자동 생성
------------------------------------------------------------
"""

import os
import json
import urllib.parse
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from pathlib import Path

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=210.217.42.170,7400;"
    "DATABASE=COF;"
    "UID=gsdb;"
    "PWD=gs0905!;"
    "Encrypt=no;"
    "TrustServerCertificate=yes;"
)
params = urllib.parse.quote_plus(connection_string)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")


# ✅ metadata 폴더 보장
Path("metadata").mkdir(exist_ok=True)

def generate_metadata(table_name: str, schema: str = "dbo"):
    """특정 테이블의 구조를 읽어 metadata JSON 생성"""
    with engine.connect() as conn:
        print(f"🔍 Reading table structure: {schema}.{table_name}")

        # 컬럼 메타데이터 조회 쿼리
        sql = text(f"""
            SELECT 
                c.name AS column_name,
                t.name AS data_type,
                c.max_length,
                c.is_nullable,
                c.is_identity,
                c.column_id,
                ISNULL(i.is_primary_key, 0) AS is_primary_key
            FROM sys.columns c
            INNER JOIN sys.types t ON c.user_type_id = t.user_type_id
            LEFT JOIN sys.index_columns ic ON ic.object_id = c.object_id AND ic.column_id = c.column_id
            LEFT JOIN sys.indexes i ON ic.object_id = i.object_id AND ic.index_id = i.index_id
            WHERE c.object_id = OBJECT_ID(:tbl)
            ORDER BY c.column_id
        """)

        result = conn.execute(sql, {"tbl": f"{schema}.{table_name}"})
        rows = result.fetchall()

        if not rows:
            print(f"❌ 테이블 '{schema}.{table_name}' 을(를) 찾을 수 없습니다.")
            return

        # 컬럼 정의 변환
        columns = []
        for row in rows:
            col_type = row.data_type
            if row.max_length and row.max_length > 0 and col_type in ["nvarchar", "varchar", "char", "nchar"]:
                col_type = f"{col_type}({row.max_length})"
            columns.append({
                "name": row.column_name,
                "type": col_type,
                "primary_key": bool(row.is_primary_key),
                "autoincrement": bool(row.is_identity),
                "nullable": bool(row.is_nullable)
            })

        # 기본 프로시저명 추정
        table_upper = table_name.upper()
        procedures = {
            "get_all": f"PRC_{table_upper}_GET_ALL",
            "get_by_id": f"PRC_{table_upper}_GET_BY_ID",
            "create": f"PRC_{table_upper}_INSERT",
            "update": f"PRC_{table_upper}_UPDATE",
            "delete": f"PRC_{table_upper}_DELETE"
        }

        metadata = {
            "table_name": table_name,
            "schema": schema,
            "columns": columns,
            "procedures": procedures,
            "description": f"Auto-generated metadata for {schema}.{table_name}"
        }

        # JSON 저장
        out_path = Path(f"metadata/{table_name}_meta.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=4)

        print(f"✅ Metadata file created: {out_path}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("❌ 사용법: python generate_metadata_from_db.py <table_name> [schema]")
        sys.exit(1)

    table = sys.argv[1]
    schema = sys.argv[2] if len(sys.argv) > 2 else "dbo"
    generate_metadata(table, schema)
