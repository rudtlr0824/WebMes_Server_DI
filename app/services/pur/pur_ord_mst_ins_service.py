# app/services/pur/pur_ord_mst_ins_service.py
from sqlalchemy.orm import Session
from app.schemas.pur.pur_ord_mst_ins_schema import PurOrdMstInsReq, PurOrdMstInsRes


class PurOrdMstInsService:
    @staticmethod
    def insert_pur_ord_mst(*, db: Session, chnl_cd: str, login_usr_id: str, payload: PurOrdMstInsReq) -> PurOrdMstInsRes:
        sql = "EXEC dbo.SP_PUR_ORD_MST_INSERT ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?;"

        params = (
            chnl_cd,
            payload.area_cd,
            payload.pur_co_cd,
            payload.pur_dt,
            payload.pur_itm_cd,
            payload.pur_due_dt,
            payload.pur_clz_flg,
            payload.pur_rmk,
            login_usr_id,
            login_usr_id,
            payload.pur_wk_cd,
            payload.sl_rlse_no,
            payload.curr_cd,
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
            return PurOrdMstInsRes(rtn_cd="ERR", rtn_msg="프로시저 결과가 없습니다.", pur_ord_no=None)

        cols = [desc[0] for desc in cur.description]
        data = dict(zip(cols, row))

        return PurOrdMstInsRes(
            rtn_cd=(data.get("RTN_CD") or "").strip(),
            rtn_msg=(data.get("RTN_MSG") or "").strip(),
            pur_ord_no=(data.get("PUR_ORD_NO") or None),
        )
