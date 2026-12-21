# app/services/pur/pur_prc_mtrl_dtl_ins_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_prc_mtrl_dtl_ins_schema import PurPrcMtrlDtlInsReq, PurPrcMtrlDtlInsRes


class PurPrcMtrlDtlInsService:
    @staticmethod
    def insert(*, db: Session, chnl_cd: str, login_usr_id: str, payload: PurPrcMtrlDtlInsReq) -> PurPrcMtrlDtlInsRes:
        sql = """
        EXEC dbo.SP_PUR_PRC_MTRL_DTL_INSERT
             @CHNL_CD      = ?
           , @ITM_CD       = ?
           , @CO_NO        = ?
           , @CNG_APLY_DT  = ?
           , @ITM_BZTP_FLG = ?
           , @CO_UT_PRC    = ?
           , @MN_CO_FLG    = ?
           , @CRNT_PRC_FLG = ?
           , @UOM_CD       = ?
           , @LOT_VAL      = ?
           , @CURR_CD      = ?
           , @CNG_HIS_DESC = ?
           , @CRE_USR_ID   = ?
           , @UPD_USR_ID   = ?;
        """

        params = (
            chnl_cd,
            payload.itm_cd,
            payload.co_no,
            payload.cng_aply_dt,
            payload.itm_bztp_flg,
            payload.co_ut_prc,
            payload.mn_co_flg,
            payload.crnt_prc_flg,
            payload.uom_cd,
            payload.lot_val,
            payload.curr_cd,
            payload.cng_his_desc,
            login_usr_id,
            login_usr_id,
        )

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(sql, params)
            row = cur.fetchone()
            db.commit()
        except Exception:
            db.rollback()
            raise

        if not row:
            return PurPrcMtrlDtlInsRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        return PurPrcMtrlDtlInsRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
        )
