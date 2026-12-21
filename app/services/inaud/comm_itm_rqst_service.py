"""One connection and one caller-owned transaction for each write operation."""
from fastapi import HTTPException
from pydantic import ValidationError

from app.schemas.inaud.comm_itm_rqst_schema import (
    BatchResult, DeleteResult, DetailResult, DetailRow, MasterRow, WriteResult,
)


def camel(name):
    parts = name.lower().split("_")
    return parts[0] + "".join(part.title() for part in parts[1:])


# All identifiers are static; only values are passed as ODBC parameters.
OPERATIONS = {
    "insert": ("INSERT", ("RQST_DT", "RQST_DEPT_ID", "RQST_USR_ID"), WriteResult),
    "update": ("UPDATE", ("RQST_ITM_NO", "RQST_DT", "RQST_DEPT_ID", "RQST_USR_ID"), WriteResult),
    "detail_insert": ("DTL_INSERT", ("RQST_ITM_NO", "RQST_ITM_CD", "RQST_ITM_QTY", "RQST_ITM_RSN", "RQST_ITM_RMK"), DetailResult),
    "detail_update": ("DTL_UPDATE", ("RQST_ITM_NO", "RQST_ITM_SEQ", "RQST_ITM_CD", "RQST_ITM_QTY", "RQST_ITM_RSN", "RQST_ITM_RMK"), DetailResult),
    "detail_delete": ("DTL_DELETE", ("RQST_ITM_NO", "RQST_ITM_SEQ"), DetailResult),
    "delete": ("DELETE", ("RQST_ITM_NO",), DeleteResult),
}


class CommItmRqstService:
    @staticmethod
    def _rows(cur, suffix, parameters):
        sql = "EXEC dbo.SP_COMM_ITM_RQST_" + suffix + " " + ", ".join("@" + key + " = ?" for key in parameters)
        cur.execute(sql, tuple(parameters.values()))
        result = None
        while True:
            if cur.description is not None:
                if result is not None:
                    raise RuntimeError("Unexpected additional procedure result set")
                columns = [column[0] for column in cur.description]
                result = [dict(zip(columns, row)) for row in cur.fetchall()]
            if not cur.nextset():
                break
        if result is None:
            raise RuntimeError("Procedure did not return a result set")
        return result

    @staticmethod
    def _write(cur, action, channel, user, values):
        suffix, fields, response_type = OPERATIONS[action]
        params = {"CHNL_CD": channel}
        params.update({field: values[camel(field)] for field in fields})
        if action not in ("delete", "detail_delete"):
            params["LOGIN_USR_ID"] = user
        rows = CommItmRqstService._rows(cur, suffix, params)
        if len(rows) != 1 or rows[0].get("RTN_CD") != "OK":
            raise RuntimeError("Procedure did not return one successful result")
        result = response_type.model_validate({camel(k): v for k, v in rows[0].items()})
        if action != "insert" and result.rqstItmNo != values["rqstItmNo"]:
            raise RuntimeError("Procedure returned a different request number")
        if action in ("detail_update", "detail_delete") and result.rqstItmSeq != values["rqstItmSeq"]:
            raise RuntimeError("Procedure returned a different detail sequence")
        return result

    @staticmethod
    def write(*, db, channel, user, action, values):
        cur = None
        try:
            cur = db.connection().connection.cursor()
            # Establish the outer SQL transaction BEFORE a procedure inspects @@TRANCOUNT.
            cur.execute("IF @@TRANCOUNT = 0 BEGIN TRANSACTION;")
            while cur.nextset():
                pass
            if action == "batch":
                number = values["rqstItmNo"]
                master = CommItmRqstService._write(cur, "insert" if number is None else "update", channel, user, values)
                number = master.rqstItmNo
                results = {}
                for field, operation, output in (
                    ("deleteItems", "detail_delete", "deletedItems"),
                    ("updateItems", "detail_update", "updatedItems"),
                    ("insertItems", "detail_insert", "insertedItems"),
                ):
                    results[output] = [CommItmRqstService._write(cur, operation, channel, user, {**item, "rqstItmNo": number}) for item in values[field]]
                result = BatchResult(rtnCd="OK", rtnMsg="일괄 저장되었습니다.", rqstItmNo=number, **results)
            else:
                result = CommItmRqstService._write(cur, action, channel, user, values)
            cur.close()
            cur = None
            db.commit()
            return result
        except ValidationError as exc:
            db.rollback()
            raise RuntimeError("Invalid procedure response") from exc
        except Exception:
            db.rollback()
            raise
        finally:
            if cur is not None:
                cur.close()

    @staticmethod
    def get_list(*, db, channel, fm_dt=None, to_dt=None, search=None, number=None):
        if fm_dt and to_dt and fm_dt > to_dt:
            raise HTTPException(status_code=400, detail="조회 시작일은 종료일보다 클 수 없습니다.")
        if to_dt is not None and to_dt.year == 9999 and to_dt.month == 12 and to_dt.day == 31:
            raise HTTPException(status_code=400, detail="조회 종료일은 9999-12-31보다 이전이어야 합니다.")
        cur = db.connection().connection.cursor()
        try:
            if number is not None:
                suffix, params, row_type = "DTL_LIST", {"CHNL_CD": channel, "RQST_ITM_NO": number}, DetailRow
            else:
                suffix, params, row_type = "LIST", {
                    "CHNL_CD": channel, "FM_DT": fm_dt.isoformat() if fm_dt else None,
                    "TO_DT": to_dt.isoformat() if to_dt else None, "SEARCH": search.strip() or None if search is not None else None,
                }, MasterRow
            rows = CommItmRqstService._rows(cur, suffix, params)
            # Guard against accidental result leakage if the stored procedure contract changes.
            if any(row.get("CHNL_CD") != channel or (number is not None and row.get("RQST_ITM_NO") != number) for row in rows):
                raise RuntimeError("Procedure returned rows outside the requested scope")
            return [row_type.model_validate({camel(k): v for k, v in row.items()}) for row in rows]
        finally:
            cur.close()
