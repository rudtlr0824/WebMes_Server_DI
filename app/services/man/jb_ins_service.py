from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.man.jb_ins_schema import (
    JbInsertData,
    JbInsertRequest,
    JbInsertResponse,
)


class JbInsertService:

    @staticmethod
    def insert_jb(
        *,
        db: Session,
        chnl_cd: str,
        req: JbInsertRequest,
        usr_id: str,
    ) -> JbInsertResponse:

        sql = text("""
            EXEC dbo.SP_JB_INSERT
                 @CHNL_CD       = :chnl_cd,
                 @PROD_ORD_NO   = :prod_ord_no,
                 @ROUT_ITM_CD   = :rout_itm_cd,
                 @CRE_USR_ID    = :usr_id,
                 @UPD_USR_ID    = :usr_id,
                 @MAKE_DT       = :make_dt,
                 @MAKE_END_DT   = :make_end_dt,
                 @MAKE_USR_ID   = :make_usr_id,
                 @ITM_QTY       = :itm_qty,
                 @EQ_NO         = :eq_no,
                 @MOLD_NO       = :mold_no,
                 @CLZ_FLG       = :clz_flg,
                 @N2ND_ROUT_RMK = :n2nd_rout_rmk,
                 @LOC_CD        = :loc_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "prod_ord_no": req.prodOrdNo,
                "rout_itm_cd": req.routItmCd,
                "usr_id": usr_id,
                "make_dt": req.makeDt,
                "make_end_dt": req.makeEndDt,
                "make_usr_id": req.makeUsrId,
                "itm_qty": req.itmQty,
                "eq_no": req.eqNo,
                "mold_no": req.moldNo,
                "clz_flg": req.clzFlg,
                "n2nd_rout_rmk": req.n2ndRoutRmk,
                "loc_cd": req.locCd,
            },
        )

        row = result.fetchone()
        db.commit()

        if not row:
            return JbInsertResponse(
                rtnCd="FAIL",
                rtnMsg="No response from procedure",
                data=None,
            )

        result_data = row._mapping
        rtn_cd = result_data.get("RTN_CD") or result_data.get("rtnCd") or "FAIL"
        rtn_msg = result_data.get("RTN_MSG") or result_data.get("rtnMsg") or ""
        proc_lot_no = result_data.get("PROC_LOT_NO") or result_data.get("procLotNo")

        return JbInsertResponse(
            rtnCd=rtn_cd,
            rtnMsg=rtn_msg,
            data=(
                JbInsertData(procLotNo=proc_lot_no)
                if rtn_cd == "OK" and proc_lot_no
                else None
            ),
        )
