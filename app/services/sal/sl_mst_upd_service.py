from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.sal.sl_mst_upd_schema import SlMstUpdRequest, SlMstUpdResponse


class SlMstUpdService:
    @staticmethod
    def update_sl_mst(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        sl_rlse_no: str,  
        payload: SlMstUpdRequest,
    ) -> SlMstUpdResponse:
        sql = """
        EXEC dbo.SP_SAL_SL_MST_UPD
              ?, ?,  ?, ?, ?,  ?, ?,  ?,  ?, ?, ?, ?, ?, ?, ?, ?, ?, ?;
        """

        params = (
            chnl_cd,                 # @CHNL_CD
            sl_rlse_no,      # @SL_RLSE_NO

            payload.sl_rlse_dt,      # @SL_RLSE_DT
            payload.sl_co_cd,        # @SL_CO_CD
            payload.sl_area_cd,      # @SL_AREA_CD

            payload.sl_trsp_cd,      # @SL_TRSP_CD
            payload.sl_trsp_veh_cd,  # @SL_TRSP_VEH_CD

            login_usr_id,            # @UPD_USR_ID

            payload.sl_rmk,          # @SL_RMK
            payload.due_dt,          # @DUE_DT
            payload.sl_doc_file_nm,  # @SL_DOC_FILE_NM
            payload.sl_doc_file,     # @SL_DOC_FILE
            payload.sl_ctrt_nm,      # @SL_CTRT_NM
            payload.sl_pur_nm,       # @SL_PUR_NM
            payload.sl_n1st_cd,      # @SL_N1ST_CD
            payload.sl_n2nd_cd,      # @SL_N2ND_CD
            payload.sl_clss_cd,      # @SL_CLSS_CD
            payload.due_fx_dt,       # @DUE_FX_DT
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
            return SlMstUpdResponse(rtnCd="ERR", rtnMsg="프로시저 결과가 없습니다.")

        cols = [desc[0] for desc in cur.description]  # RTN_CD, RTN_MSG
        data = dict(zip(cols, row))

        return SlMstUpdResponse(
            rtnCd=(data.get("RTN_CD") or "").strip(),
            rtnMsg=(data.get("RTN_MSG") or "").strip(),
        )