from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.bom_upd_schema import (
    BomUpdateRequest,
    BomUpdateResponse,
)


class BomUpdateService:

    @staticmethod
    def update_bom(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: BomUpdateRequest,
    ) -> BomUpdateResponse:

        sql = text("""
            EXEC dbo.SP_CD_BOM_UPDATE
                 @CHNL_CD = :chnl_cd,
                 @ASSY_CD = :assy_cd,
                 @CMPO_CD = :cmpo_cd,
                 @ASSY_SEQ = :assy_seq,
                 @ROUT_CD = :rout_cd,
                 @INP_QTY = :inp_qty,
                 @TOR_VAL = :tor_val,
                 @BOM_DESC = :bom_desc,
                 @LOC_RMK = :loc_rmk,
                 @EQ_NO = :eq_no,
                 @LOSS_RT = :loss_rt,
                 @MSEQ = :mseq,
                 @SEQ = :seq,
                 @UPSEQ = :upseq,
                 @CMPO_SEQ = :cmpo_seq,
                 @USE_ST_DT = :use_st_dt,
                 @USE_END_DT = :use_end_dt,
                 @LOGIN_USR_ID = :login_usr_id,
                 @NEW_CMPO_CD = :new_cmpo_cd
        """)

        try:
            result = db.execute(sql, {
                "chnl_cd": chnl_cd,
                "assy_cd": payload.assyCd,
                "cmpo_cd": payload.cmpoCd,
                "new_cmpo_cd": payload.newCmpoCd,
                "assy_seq": payload.assySeq,
                "rout_cd": payload.routCd,
                "inp_qty": payload.inpQty,
                "tor_val": payload.torVal,
                "bom_desc": payload.bomDesc,
                "loc_rmk": payload.locRmk,
                "eq_no": payload.eqNo,
                "loss_rt": payload.lossRt,
                "mseq": payload.mseq,
                "seq": payload.seq,
                "upseq": payload.upseq,
                "cmpo_seq": payload.cmpoSeq,
                "use_st_dt": None if payload.useStDt in (None, "string", "") else payload.useStDt,
                "use_end_dt": None if payload.useEndDt in (None, "string", "") else payload.useEndDt,
                "login_usr_id": login_usr_id,
            })

            row = result.fetchone()
            if row is None:
                raise RuntimeError("BOM update returned no result")
            if row.RESULT == 1:
                db.commit()
            else:
                db.rollback()

        except Exception:
            db.rollback()
            raise

        return BomUpdateResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )