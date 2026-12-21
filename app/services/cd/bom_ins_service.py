from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.bom_ins_schema import (
    BomInsertRequest,
    BomInsertResponse,
)


class BomInsertService:

    @staticmethod
    def insert_bom(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: BomInsertRequest,
    ) -> BomInsertResponse:

        sql = text("""
            EXEC dbo.SP_CD_BOM_INSERT
                 @CHNL_CD = :chnl_cd,
                 @CMPO_CD = :cmpo_cd,
                 @ASSY_CD = :assy_cd,
                 @ROUT_CD = :rout_cd,
                 @INP_QTY = :inp_qty,
                 @TOR_VAL = :tor_val,
                 @BOM_DESC = :bom_desc,
                 @LOC_RMK = :loc_rmk,
                 @USE_ST_DT = :use_st_dt,
                 @USE_END_DT = :use_end_dt,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "cmpo_cd": payload.cmpoCd,
            "assy_cd": payload.assyCd,
            "rout_cd": payload.routCd,
            "inp_qty": payload.inpQty,
            "tor_val": payload.torVal,
            "bom_desc": payload.bomDesc,
            "loc_rmk": payload.locRmk,
            "use_st_dt": payload.useStDt,
            "use_end_dt": payload.useEndDt,
            "login_usr_id": login_usr_id,
        })

        row = result.fetchone()
        db.commit()

        return BomInsertResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )