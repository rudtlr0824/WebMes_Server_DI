import json
from decimal import Decimal

from sqlalchemy.orm import Session

from app.schemas.sal.clt_bil_upd_schema import CltBilUpdReq, CltBilUpdRes


class CltBilUpdService:
    @staticmethod
    def update_clt_bil(*, db: Session, chnl_cd: str, login_usr_id: str, payload: CltBilUpdReq) -> CltBilUpdRes:
        # Pydantic JSON mode preserves Decimal as a string without a float conversion.
        detail_json = json.dumps([detail.model_dump(mode="json") for detail in payload.details], ensure_ascii=False)
        sql = """
            EXEC dbo.SP_SAL_CLT_BIL_UPDATE
                 @CHNL_CD = ?, @AREA_CD = ?, @CLT_BIL_NO = ?, @CLT_BIL_DT = ?,
                 @DETAIL_JSON = ?, @USR_ID = ?, @CLT_CD = ?, @BANK_ACCT_CD = ?,
                 @BANK_ACCT_NM = ?, @CLT_USR_NM = ?, @BIL_RMK = ?,
                 @CLT_BIL_CD = ?, @CLT_DC_RT = ?, @LOSS_FLG = ?;
        """
        params = (
            chnl_cd, payload.areaCd, payload.cltBilNo, payload.cltBilDt,
            detail_json, login_usr_id, payload.cltCd, payload.bankAcctCd,
            payload.bankAcctNm, payload.cltUsrNm, payload.bilRmk,
            payload.cltBilCd, payload.cltDcRt, payload.lossFlg,
        )
        cur = None
        try:
            cur = db.connection().connection.cursor()
            cur.execute(sql, params)
            # Skip row-count messages emitted before the procedure's result set.
            while cur.description is None:
                if not cur.nextset():
                    raise RuntimeError("수금수정 프로시저 결과가 없습니다.")
            row = cur.fetchone()
            if row is None:
                raise RuntimeError("수금수정 프로시저 결과가 없습니다.")
            data = dict(zip([column[0] for column in cur.description], row))
            if data.get("RTN_CD") != "OK":
                raise RuntimeError("수금수정 프로시저가 성공 결과를 반환하지 않았습니다.")
            response = CltBilUpdRes(
                cltBilCd=data.get("CLT_BIL_CD"), cltDcRt=data.get("CLT_DC_RT"),
                cltDcAmt=data.get("CLT_DC_AMT") if data.get("CLT_DC_AMT") is not None else Decimal("0"),
                settleAmt=data.get("SETTLE_AMT"), lossFlg=data.get("LOSS_FLG"),
                rtnCd=data.get("RTN_CD"), cltBilNo=data.get("CLT_BIL_NO"),
                chnlCd=data.get("CHNL_CD"), areaCd=data.get("AREA_CD"),
                cltCoCd=data.get("CLT_CO_CD"), cltAmt=data.get("CLT_AMT"), dtlCnt=data.get("DTL_CNT"),
                insCnt=data.get("INS_CNT"), updCnt=data.get("UPD_CNT"), delCnt=data.get("DEL_CNT"),
            )
            # Drain remaining messages so deferred SQL errors are seen before commit.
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
