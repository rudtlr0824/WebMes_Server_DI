# app/services/pur/mtrl_mrp_calc_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.mtrl_mrp_calc_schema import MtrlMrpCalcReq, MtrlMrpCalcRes


class MtrlMrpCalcService:
    @staticmethod
    def calc(*, db: Session, chnl_cd: str, payload: MtrlMrpCalcReq) -> MtrlMrpCalcRes:
        # SP_MRP_CALC는 결과 SELECT(RTN_CD/RTN_MSG) 없이 TB_MRP_OUTQTY만 갱신하는 프로시저라,
        # 예외 없이 끝나면 성공으로 간주한다.
        sql = """
        EXEC dbo.SP_MRP_CALC
             @CHNL_CD   = ?
           , @GITNBR    = ?
           , @GNQTY     = ?
           , @ORDER_NO  = ?
           , @ORDER_SEQ = ?;
        """

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(
                sql,
                (
                    chnl_cd,
                    payload.gitnbr,
                    payload.gnqty,
                    payload.order_no,
                    payload.order_seq,
                ),
            )
            db.commit()
        except Exception:
            db.rollback()
            raise

        return MtrlMrpCalcRes(rtn_cd="OK", rtn_msg="소요량 계산이 완료되었습니다.")
