import os
import urllib.parse
import pyodbc
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base

# 🔹 .env 로드
load_dotenv()

# 🔹 환경 변수 불러오기
server = os.getenv("MSSQL_SERVER")
database = os.getenv("MSSQL_DATABASE")
username = os.getenv("MSSQL_USER")
password = os.getenv("MSSQL_PASSWORD")
driver = os.getenv("MSSQL_DRIVER", "ODBC Driver 18 for SQL Server")
encrypt = os.getenv("MSSQL_ENCRYPT", "no")
trust_cert = os.getenv("MSSQL_TRUST_CERT", "yes")

# 🔹 연결 문자열 구성
connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={password};"
    f"Encrypt={encrypt};"
    f"TrustServerCertificate={trust_cert};"
)

# 🔹 SQLAlchemy 연결
params = urllib.parse.quote_plus(connection_string)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

# 🔹 세션 & Base 선언
SessionLocal = sessionmaker(autoflush=False, bind=engine)
Base = declarative_base()

JWT_SECRET = os.getenv("JWT_SECRET", "REPLACE_ME_WITH_LONG_RANDOM_SECRET")
JWT_ALG = "HS256"

def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
        db.commit()          # ✅ 정상 종료 시 커밋
    except:
        db.rollback()        # ✅ 예외 시 롤백
        raise
    finally:
        db.close()
