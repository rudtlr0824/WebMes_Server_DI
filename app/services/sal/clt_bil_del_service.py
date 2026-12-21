from sqlalchemy.orm import Session

from app.schemas.sal.clt_bil_del_schema import CltBilDelReq, CltBilDelRes


class CltBilDelService:
    @staticmethod
    def delete_clt_bil(*, db: Session, chnl_cd: str, login_usr_id: str, payload: CltBilDelReq) -> CltBilDelRes:
        sql = """
            EXEC dbo.SP_SAL_CLT_BIL_DELETE
                 @CHNL_CD = ?, @AREA_CD = ?, @CLT_BIL_NO = ?, @USR_ID = ?;
        """
        params = (chnl_cd, payload.areaCd, payload.cltBilNo, login_usr_id)
        cur = None
        try:
            cur = db.connection().connection.cursor()
            cur.execute(sql, params)
            while cur.description is None:
                if not cur.nextset():
                    raise RuntimeError("수금삭제 프로시저 결과가 없습니다.")
            row = cur.fetchone()
            if row is None:
                raise RuntimeError("수금삭제 프로시저 결과가 없습니다.")
            data = dict(zip([column[0] for column in cur.description], row))
            if data.get("RTN_CD") != "OK":
                raise RuntimeError("수금삭제 프로시저가 성공 결과를 반환하지 않았습니다.")
            response = CltBilDelRes(
                rtnCd=data.get("RTN_CD"), chnlCd=data.get("CHNL_CD"), areaCd=data.get("AREA_CD"),
                cltBilNo=data.get("CLT_BIL_NO"), cltCoCd=data.get("CLT_CO_CD"),
                cltAmt=data.get("CLT_AMT"), mstDelCnt=data.get("MST_DEL_CNT"),
                dtlDelCnt=data.get("DTL_DEL_CNT"), delUsrId=data.get("DEL_USR_ID"),
            )
            while cur.nextset():
                pass
            cur.close()
            cur = None
            db.commit()
            return response
        except Exception:
            db.rollback()
            raise
        finally:
            if cur is not None:
                cur.close()
