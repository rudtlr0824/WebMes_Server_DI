import json
from sqlalchemy.orm import Session
from app.schemas.sal.sal_rtn_del_schema import SalRtnDelReq, SalRtnDelRes


class SalRtnDelService:
    @staticmethod
    def execute(*, db: Session, chnl_cd: str, login_usr_id: str, payload: SalRtnDelReq, rtn_no: str | None = None, rtn_seq: int | None = None) -> SalRtnDelRes:
        sql = 'EXEC dbo.SP_SAL_RTN_DELETE @CHNL_CD = ?, @RTN_NO = ?, @RTN_SEQ = ?, @CANCEL_RSN = ?, @UPD_USR_ID = ?'
        params = (chnl_cd, rtn_no, rtn_seq, payload.cancelRsn, login_usr_id,)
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
            result = [SalRtnDelRes(**{
                "rtnCd": row.get("RTN_CD"),
                "rtnMsg": row.get("RTN_MSG"),
                "rtnNo": row.get("RTN_NO"),
                "rtnSeq": row.get("RTN_SEQ"),
                "orgInsrlNo": row.get("ORG_INSRL_NO"),
                "orgInsrlSeq": row.get("ORG_INSRL_SEQ"),
                "itmCd": row.get("ITM_CD"),
                "rtnQty": row.get("RTN_QTY"),
                "rtnSt": row.get("RTN_ST"),
                "rtnStNm": row.get("RTN_ST_NM"),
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
