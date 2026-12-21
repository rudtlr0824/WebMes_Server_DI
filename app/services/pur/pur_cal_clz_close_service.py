# app/services/pur/pur_cal_clz_close_service.py
from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from app.schemas.pur.pur_cal_clz_close_schema import PurCalClzCloseReq, PurCalClzCloseRes


class PurCalClzCloseService:
    """매입정산마감 - 상세 마감정보 수정"""

    _CLOSE_SQL = """
    EXEC dbo.SP_PURCHASECLOSE
        @CHNL_CD    = ?
      , @INSRL_NO   = ?
      , @INSRL_SEQ  = ?
      , @CLZ_FLG    = ?
      , @CLZ_DT     = ?
      , @UPD_USR_ID = ?
      , @UPD_DT     = ?;
    """

    @classmethod
    def close(cls, *, db: Session, chnl_cd: str, login_usr_id: str, payload: PurCalClzCloseReq) -> PurCalClzCloseRes:
        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            if payload.clz_flg == "Y" and not payload.fm_dt:
                raise ValueError("마감 처리에는 FM_DT가 필요합니다.")

            upd_dt = datetime.now()
            clz_dt = payload.fm_dt if payload.clz_flg == "Y" else None

            for item in payload.items:
                cur.execute(cls._CLOSE_SQL, (
                    chnl_cd,
                    item.insrl_no,
                    item.insrl_seq,
                    payload.clz_flg,
                    clz_dt,
                    login_usr_id,
                    upd_dt,
                ))
            db.commit()
            return PurCalClzCloseRes(rtn_cd="OK", rtn_msg="마감 처리가 완료되었습니다.")

        except Exception:
            db.rollback()
            raise
