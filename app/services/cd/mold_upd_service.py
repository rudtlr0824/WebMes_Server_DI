from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.mold_upd_schema import (
    MoldUpdateRequest,
    MoldUpdateResponse,
)


class MoldUpdateService:

    @staticmethod
    def update_mold(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: MoldUpdateRequest,
    ) -> MoldUpdateResponse:

        sql = text("""
            EXEC dbo.SP_CD_MOLD_UPDATE
                 @CHNL_CD = :chnl_cd,
                 @GBN = :gbn,
                 @MOLD_NO = :mold_no,
                 @MOLD_SEQ = :mold_seq,
                 @MOLD_NM = :mold_nm,
                 @MOLD_SZ = :mold_sz,
                 @ITM_CD = :itm_cd,
                 @MOLD_MAKE_DT = :mold_make_dt,
                 @MOLD_GRD_CD = :mold_grd_cd,
                 @GNTE_SHOT_QTY = :gnte_shot_qty,
                 @MAKE_CO_CD = :make_co_cd,
                 @USE_SHOT_QTY = :use_shot_qty,
                 @MOLD_CAPA_QTY = :mold_capa_qty,
                 @PRS_CD = :prs_cd,
                 @PRSURE_VAL = :prsure_val,
                 @DISCRD_DT = :discrd_dt,
                 @DISCRD_RSN = :discrd_rsn,
                 @MOLD_RMK = :mold_rmk,
                 @DELT_FLG = :delt_flg,
                 @LOGIN_USR_ID = :login_usr_id,
                 @CYC_TIME = :cyc_time,
                 @UOM_WGT = :uom_wgt,
                 @UOM_RUN_WGT = :uom_run_wgt
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "gbn": payload.gbn,
            "mold_no": payload.moldNo,
            "mold_seq": payload.moldSeq,
            "mold_nm": payload.moldNm,
            "mold_sz": payload.moldSz,
            "itm_cd": payload.itmCd,
            "mold_make_dt": payload.moldMakeDt,
            "mold_grd_cd": payload.moldGrdCd,
            "gnte_shot_qty": payload.gnteShotQty,
            "make_co_cd": payload.makeCoCd,
            "use_shot_qty": payload.useShotQty,
            "mold_capa_qty": payload.moldCapaQty,
            "prs_cd": payload.prsCd,
            "prsure_val": payload.prsureVal,
            "discrd_dt": payload.discrdDt,
            "discrd_rsn": payload.discrdRsn,
            "mold_rmk": payload.moldRmk,
            "delt_flg": payload.deltFlg,
            "login_usr_id": login_usr_id,
            "cyc_time": payload.cycTime,
            "uom_wgt": payload.uomWgt,
            "uom_run_wgt": payload.uomRunWgt,
        })

        row = result.fetchone()
        db.commit()

        return MoldUpdateResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )