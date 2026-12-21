import json
from sqlalchemy.orm import Session
from app.schemas.sal.sal_rtn_ins_schema import SalRtnInsReq, SalRtnInsRes


class SalRtnInsService:
    @staticmethod
    def execute(*, db: Session, chnl_cd: str, login_usr_id: str, payload: SalRtnInsReq, rtn_no: str | None = None, rtn_seq: int | None = None) -> list[SalRtnInsRes]:
        detail_json = json.dumps([d.model_dump(mode="json") for d in payload.details], ensure_ascii=False)
        sql = 'EXEC dbo.SP_SAL_RTN_INSERT @CHNL_CD = ?, @RTN_DT = ?, @AREA_CD = ?, @CO_NO = ?, @RTN_USR_ID = ?, @RTN_RMK = ?, @DTL_JSON = ?, @CRE_USR_ID = ?, @UPD_USR_ID = ?'
        params = (chnl_cd, payload.rtnDt, payload.areaCd, payload.coNo, payload.rtnUsrId, payload.rtnRmk, detail_json, login_usr_id, login_usr_id,)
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
            result = [SalRtnInsRes(**{
                "rtnCd": row.get("RTN_CD"),
                "rtnMsg": row.get("RTN_MSG"),
                "rtnNo": row.get("RTN_NO"),
                "rtnDt": row.get("RTN_DT"),
                "rtnSeq": row.get("RTN_SEQ"),
                "orgInsrlNo": row.get("ORG_INSRL_NO"),
                "orgInsrlSeq": row.get("ORG_INSRL_SEQ"),
                "itmCd": row.get("ITM_CD"),
                "rtnQty": row.get("RTN_QTY"),
                "rtnSt": row.get("RTN_ST"),
            }) for row in rows]
            while cur.nextset():
                pass
            cur.close()
            cur = None
            db.commit()
            return result
        except Exception:
            db.rollback()
            raise
        finally:
            if cur is not None:
                cur.close()
