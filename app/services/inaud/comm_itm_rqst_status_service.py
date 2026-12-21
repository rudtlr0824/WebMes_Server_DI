from fastapi import HTTPException

from app.schemas.inaud.comm_itm_rqst_status_schema import CommItmRqstStatusRow
from app.services.inaud.comm_itm_rqst_service import camel


class CommItmRqstStatusService:
    @staticmethod
    def get_list(*, db, channel, fm_dt=None, to_dt=None):
        if fm_dt and to_dt and fm_dt > to_dt:
            raise HTTPException(status_code=400, detail="청구 시작일은 종료일보다 클 수 없습니다.")
        cur = db.connection().connection.cursor()
        try:
            cur.execute("""
                EXEC dbo.SP_COMM_ITM_RQST_STATUS_LIST
                     @CHNL_CD = ?, @FM_DT = ?, @TO_DT = ?
            """, (channel, fm_dt.isoformat() if fm_dt else None, to_dt.isoformat() if to_dt else None))
            rows = None
            while True:
                if cur.description is not None:
                    if rows is not None:
                        raise RuntimeError("Unexpected additional status result set")
                    columns = [column[0] for column in cur.description]
                    rows = [dict(zip(columns, row)) for row in cur.fetchall()]
                if not cur.nextset():
                    break
            if rows is None:
                raise RuntimeError("Missing material request status result set")
            # Preserve every SQL row, including unissued details and repeated issue rounds.
            # Quantities and remaining balances are owned by the procedure.
            return [CommItmRqstStatusRow.model_validate({camel(key): value for key, value in row.items()}) for row in rows]
        finally:
            cur.close()
