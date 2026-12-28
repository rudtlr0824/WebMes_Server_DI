"""Read-only smoke test for the dedicated DI deployment. Never log credentials."""
from dotenv import load_dotenv


def main():
    if not load_dotenv(r"E:\DI_MES\shared\.env", encoding="utf-8-sig", override=True):
        raise SystemExit("DI configuration missing")
    from database import engine, database
    from sqlalchemy.exc import DBAPIError

    if database != "DB_DI":
        raise SystemExit("Unexpected DI database configuration")
    try:
        with engine.connect() as conn:
            if conn.exec_driver_sql("SELECT DB_NAME(), 1").one() != ("DB_DI", 1):
                raise SystemExit("Unexpected DI database response")
    except DBAPIError as exc:
        message = str(exc.orig)
        if "18456" in message:
            raise SystemExit("SQL login rejected (18456)") from None
        if "-2146893019" in message:
            raise SystemExit("SQL certificate chain is untrusted") from None
        raise SystemExit("DI database connection failed") from None
    print("DI database connection OK")


if __name__ == "__main__":
    main()
