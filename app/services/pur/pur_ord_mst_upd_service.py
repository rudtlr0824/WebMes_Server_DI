# app/services/pur/pur_ord_mst_upd_service.py
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.pur.pur_ord_mst_upd_schema import PurOrdMstUpdReq, PurOrdMstUpdRes


class PurOrdMstUpdService:
    @staticmethod
    def update_pur_ord_mst(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        pur_ord_no: str,
        payload: PurOrdMstUpdReq,
    ) -> PurOrdMstUpdRes:
        sql = """
        EXEC dbo.SP_PUR_ORD_MST_UPDATE
              ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?;
        """

        params = (
            chnl_cd,                    # @CHNL_CD
            pur_ord_no,                 # @PUR_ORD_NO
            payload.area_cd,            # @AREA_CD

            payload.pur_co_cd,          # @PUR_CO_CD
            payload.pur_dt,             # @PUR_DT
            payload.pur_itm_cd,         # @PUR_ITM_CD
            payload.pur_due_dt,         # @PUR_DUE_DT
            payload.pur_rmk,            # @PUR_RMK

            payload.pur_nm,             # @PUR_NM
            payload.pur_ctrt_nm,        # @PUR_CTRT_NM
            payload.py_gv_cndtn,        # @PY_GV_CNDTN
            payload.pur_n1st_cd,        # @PUR_N1ST_CD
            payload.pur_n2nd_cd,        # @PUR_N2ND_CD

            payload.pur_doc_file,       # @PUR_DOC_FILE
            payload.pur_doc_file_nm,    # @PUR_DOC_FILE_NM

            login_usr_id,                # @UPD_USR_ID
            payload.curr_cd,             # @CURR_CD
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
            return PurOrdMstUpdRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]  # RTN_CD, RTN_MSG
        data = dict(zip(cols, row))

        return PurOrdMstUpdRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
        )
