from datetime import date
from xml.etree.ElementTree import Element, SubElement, tostring

from fastapi import HTTPException
from pydantic import ValidationError

from app.schemas.inaud.comm_itm_out_schema import (
    CommItmOutDeleteResult, CommItmOutDetailRow, CommItmOutHistoryRow, CommItmOutIssueResult, CommItmOutMasterRow,
)
from app.services.inaud.comm_itm_rqst_service import camel


class CommItmOutService:
    @staticmethod
    def items_xml(items):
        root = Element("ITEMS")
        for item in items:
            node = SubElement(root, "ITEM")
            SubElement(node, "RQST_ITM_SEQ").text = str(item.rqstItmSeq)
            SubElement(node, "OUT_QTY").text = str(item.outQty)
        return tostring(root, encoding="unicode")

    @staticmethod
    def _rows(cur, suffix, params):
        # Static identifiers, parameterized values, no INSERT EXEC or direct DML.
        if suffix not in {"LIST", "DTL_LIST", "HIST_LIST", "INSERT", "DELETE"}:
            raise ValueError("Unknown material issue operation")
        sql = "EXEC dbo.SP_COMM_ITM_OUT_" + suffix + " " + ", ".join("@" + key + " = ?" for key in params)
        cur.execute(sql, tuple(params.values()))
        rows = None
        while True:
            if cur.description is not None:
                if rows is not None:
                    raise RuntimeError("Unexpected additional procedure result set")
                columns = [column[0] for column in cur.description]
                rows = [dict(zip(columns, row)) for row in cur.fetchall()]
            if not cur.nextset():
                break
        if rows is None:
            raise RuntimeError("Missing material issue procedure result")
        return rows

    @staticmethod
    def get_list(*, db, channel, kind="master", number=None, fm_dt=None, to_dt=None, search=None):
        if fm_dt and to_dt and fm_dt > to_dt:
            raise HTTPException(status_code=400, detail="조회 시작일은 종료일보다 클 수 없습니다.")
        if to_dt == date.max:
            raise HTTPException(status_code=400, detail="조회 종료일은 9999-12-31보다 이전이어야 합니다.")
        suffix, row_type = {"master": ("LIST", CommItmOutMasterRow), "detail": ("DTL_LIST", CommItmOutDetailRow), "history": ("HIST_LIST", CommItmOutHistoryRow)}[kind]
        params = {"CHNL_CD": channel}
        if kind == "master":
            params.update(FM_DT=fm_dt.isoformat() if fm_dt else None, TO_DT=to_dt.isoformat() if to_dt else None,
                          SEARCH=(search.strip() or None) if search is not None else None)
        elif kind == "history":
            params.update(RQST_ITM_NO=None, FM_DT=fm_dt.isoformat() if fm_dt else None,
                          TO_DT=to_dt.isoformat() if to_dt else None)
        else:
            params["RQST_ITM_NO"] = number
        cur = db.connection().connection.cursor()
        try:
            rows = CommItmOutService._rows(cur, suffix, params)
            if any(row.get("CHNL_CD") != channel or (kind == "detail" and row.get("RQST_ITM_NO") != number) for row in rows):
                raise RuntimeError("Procedure returned data outside requested scope")
            items = []
            for row in rows:
                mapped = {camel(key): value for key, value in row.items()}
                if kind == "history":
                    # Additive migration: old SQL returns null for unavailable fields.
                    # Never fabricate remaining quantity from this issue's INAUD_QTY.
                    for column in ("RQST_DT", "ITM_GRP_NM", "RQST_ITM_QTY", "RMN_QTY",
                                   "RQST_ITM_RSN", "RQST_DEPT_ID", "RQST_USR_ID", "RQST_ITM_RMK"):
                        mapped[camel(column)] = row.get(column)
                items.append(row_type.model_validate(mapped))
            return items
        finally:
            cur.close()

    @staticmethod
    def insert(*, db, channel, user, payload):
        params = {"CHNL_CD": channel, "RQST_ITM_NO": payload.rqstItmNo, "INAUD_DT": payload.inaudDt,
                  "LOC_CD": payload.locCd, "ITEMS_XML": CommItmOutService.items_xml(payload.items),
                  "LOGIN_USR_ID": user, "ALLOW_NEGATIVE_STOCK": 0}
        return CommItmOutService._write(db=db, suffix="INSERT", params=params, response_type=CommItmOutIssueResult, payload=payload)

    @staticmethod
    def delete(*, db, channel, user, number, sequence):
        params = {"CHNL_CD": channel, "INSRL_NO": number, "INSRL_SEQ": sequence, "LOGIN_USR_ID": user}
        return CommItmOutService._write(db=db, suffix="DELETE", params=params, response_type=CommItmOutDeleteResult)

    @staticmethod
    def _write(*, db, suffix, params, response_type, payload=None):
        cur = None
        try:
            cur = db.connection().connection.cursor()
            cur.execute("IF @@TRANCOUNT = 0 BEGIN TRANSACTION;")
            while cur.nextset():
                pass
            rows = CommItmOutService._rows(cur, suffix, params)
            if len(rows) != 1 or rows[0].get("RTN_CD") != "OK":
                raise RuntimeError("Procedure did not return one successful result")
            result = response_type.model_validate({camel(key): value for key, value in rows[0].items()})
            if suffix == "INSERT":
                if result.rqstItmNo != payload.rqstItmNo or result.outItmCnt != len(payload.items) or result.totalOutQty != sum(item.outQty for item in payload.items):
                    raise RuntimeError("Procedure result does not match issue request")
            elif result.insrlNo != params["INSRL_NO"] or result.insrlSeq != params["INSRL_SEQ"]:
                raise RuntimeError("Procedure result does not match deletion key")
            cur.close()
            cur = None
            db.commit()
            return result
        except ValidationError as exc:
            db.rollback()
            raise RuntimeError("Invalid material issue procedure response") from exc
        except Exception:
            db.rollback()
            raise
        finally:
            if cur is not None:
                cur.close()
