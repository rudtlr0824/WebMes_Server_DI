from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.man.jb_upd_schema import (
    JbUpdateRequest,
    JbUpdateResponse,
)


class JbUpdateService:

    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        req: JbUpdateRequest,
        usr_id: str,
    ) -> JbUpdateResponse:

        sql = text("""
            EXEC dbo.SP_JB_UPDATE
                 @CHNL_CD        = :chnl_cd,
                 @PROD_ORD_NO    = :prod_ord_no,
                 @PROC_LOT_NO    = :proc_lot_no,
                 @PROD_ORD_SEQ   = :prod_ord_seq,

                 @MAKE_DT        = :make_dt,
                 @MAKE_END_DT    = :make_end_dt,
                 @MAKE_USR_ID    = :make_usr_id,
                 @ITM_QTY        = :itm_qty,
                 @EQ_NO          = :eq_no,
                 @MOLD_NO        = :mold_no,
                 @CLZ_FLG        = :clz_flg,

                 @N2ND_ROUT_RMK  = :n2nd_rout_rmk,
                 @LOC_CD         = :loc_cd,

                 @UPD_USR_ID     = :upd_usr_id
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "prod_ord_no": req.prodOrdNo,
                "proc_lot_no": req.procLotNo,
                "prod_ord_seq": req.prodOrdSeq,

                "make_dt": req.makeDt,
                "make_end_dt": req.makeEndDt,
                "make_usr_id": req.makeUsrId,
                "itm_qty": req.itmQty,
                "eq_no": req.eqNo,
                "mold_no": req.moldNo,
                "clz_flg": req.clzFlg,

                "n2nd_rout_rmk": req.n2ndRoutRmk,
                "loc_cd": req.locCd,

                "upd_usr_id": usr_id,
            },
        )

        row = result.fetchone()
        db.commit()

        return JbUpdateResponse(
            rtnCd=row.rtnCd,
            rtnMsg=row.rtnMsg,
        )