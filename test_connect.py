# test_connect.py
from database import execute_scalar, execute_all

print("DB 접속:", execute_scalar("SELECT DB_NAME();"))
print("버전:", execute_scalar("SELECT @@VERSION;"))

print("데이터베이스 목록:")
for row in execute_all("SELECT name FROM sys.databases ORDER BY name;"):
    print(" -", row["name"])