import io
import re
from pathlib import Path

from dotenv import dotenv_values
import pyodbc


def apply():
    path = Path(r"E:\DI_MES\shared\.env")
    raw = path.read_bytes()
    cfg = dotenv_values(stream=io.StringIO(raw.decode("utf-8-sig")))
    if (cfg.get("MSSQL_DATABASE") != "DB_DI" or
            cfg.get("CORS_ORIGINS", "").rstrip("/") != "https://web.cpcn.co.kr:8930" or
            cfg.get("MSSQL_ENCRYPT", "").lower() != "yes"):
        raise SystemExit("Check DI site, database and encryption configuration")
    updated, n = re.subn(rb"(?mi)^(MSSQL_TRUST_CERT[ \t]*=[ \t]*)(?:no|yes)(?=[ \t]*\r?$)",
                         rb"\g<1>yes", raw)
    if n != 1:
        raise SystemExit("Check DI certificate setting")
    conn = "DRIVER={%s};SERVER=%s;DATABASE=DB_DI;UID=%s;PWD=%s;Encrypt=yes;TrustServerCertificate=yes;" % (
        cfg["MSSQL_DRIVER"], cfg["MSSQL_SERVER"], cfg["MSSQL_USER"], cfg["MSSQL_PASSWORD"])
    try:
        with pyodbc.connect(conn, timeout=6) as db:
            if tuple(db.cursor().execute("SELECT DB_NAME(), 1").fetchone()) != ("DB_DI", 1):
                raise SystemExit("Unexpected database")
    except pyodbc.Error as exc:
        raise SystemExit("DI preflight failed: " + str(exc.args[0])[:5]) from None
    if path.read_bytes() != raw:
        raise SystemExit("Configuration changed during test")
    if updated != raw:
        tmp = path.with_name(".env.di-tls.tmp")
        with tmp.open("xb") as out:
            out.write(updated)
        tmp.replace(path)
    print("DI preflight passed with encryption required")


if __name__ == "__main__":
    apply()
