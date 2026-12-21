from sqlalchemy.orm import Session
from app.schemas.sal.sal_rtn_aprv_schema import SalRtnAprvReq, SalRtnAprvRes


class SalRtnAprvService:
    @staticmethod
    def execute(*, db: Session, chnl_cd: str, login_usr_id: str, payload: SalRtnAprvReq | None, rtn_no: str | None = None, rtn_seq: int | None = None) -> SalRtnAprvRes:
        sql = 'EXEC dbo.SP_SAL_RTN_APRV @CHNL_CD = ?, @RTN_NO = ?, @RTN_SEQ = ?, @APRV_USR_ID = ?, @INAUD_DT = ?'
        params = (chnl_cd, rtn_no, rtn_seq, login_usr_id, payload.inaudDt.isoformat() if payload and payload.inaudDt else None)
        cur = None
        try:
            cur = db.connection().connection.cursor()
            cur.execute(sql, params)
            while cur.description is None:
                if not cur.nextset():
                    raise RuntimeError("반품 프로시저 결과가 없습니다.")
            columns = [c[0] for c in cur.description]
            rows = [dict(zip(columns, row)) for row in cur.fetchall()]
            if not rows or any(row.get("RTN_CD") != "OK" for row in rows):
                raise RuntimeError("반품 프로시저가 성공 결과를 반환하지 않았습니다.")
            result = [SalRtnAprvRes(**{
                "rtnCd": row.get("RTN_CD"),
                "rtnMsg": row.get("RTN_MSG"),
                "rtnNo": row.get("RTN_NO"),
                "rtnSeq": row.get("RTN_SEQ"),
                "itmCd": row.get("ITM_CD"),
                "rtnQty": row.get("RTN_QTY"),
                "rtnSt": row.get("RTN_ST"),
                "insrlNo": row.get("INSRL_NO"),
                "insrlSeq": row.get("INSRL_SEQ"),
                "locCd": row.get("LOC_CD"),
                "lotNo": row.get("LOT_NO"),
                "aprvUsrId": row.get("APRV_USR_ID"),
                "aprvDt": row.get("APRV_DT"),
            }) for row in rows]
            while cur.nextset():
                pass
            cur.close()
            cur = None
            db.commit()
            return result[0]
        except Exception:
            db.rollback()
            raise
        finally:
            if cur is not None:
                cur.close()
