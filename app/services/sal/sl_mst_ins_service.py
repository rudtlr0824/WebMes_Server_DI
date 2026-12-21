from sqlalchemy.orm import Session
from app.schemas.sal.sl_mst_ins_schema import SlMstInsReq, SlMstInsRes

class SlMstInsService:
    @staticmethod
    def insert_sl_mst(*, db: Session, chnl_cd: str, login_usr_id: str, payload: SlMstInsReq) -> SlMstInsRes:
        sql = "EXEC dbo.SP_SAL_SL_MST_INS ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?;"

        params = (
            chnl_cd,
            payload.sl_area_cd,
            payload.sl_rlse_dt,
            payload.sl_co_cd,
            payload.sl_trsp_cd,
            payload.sl_trsp_veh_cd,
            payload.sl_rmk,
            payload.due_dt,
            payload.sl_doc_file_nm,
            payload.sl_doc_file,
            payload.sl_ctrt_nm,
            payload.sl_pur_nm,
            payload.sl_n1st_cd,
            payload.sl_n2nd_cd,
            payload.sl_clss_cd,
            payload.due_fx_dt,
            login_usr_id,
        )

        raw_conn = db.connection().connection
        cur = raw_conn.cursor()

        try:
            cur.execute(sql, params)
            row = cur.fetchone()

            # ✅ 여기서 커밋 (DB 반영)
            db.commit()

        except Exception:
            db.rollback()
            raise

        if not row:
            return SlMstInsRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.", sl_rlse_no=None)

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        return SlMstInsRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
            sl_rlse_no=(data.get("SL_RLSE_NO") or None),
        )