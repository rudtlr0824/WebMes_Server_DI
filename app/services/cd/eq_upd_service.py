from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.eq_upd_schema import (
    EqUpdateRequest,
    EqUpdateResponse,
)
import base64


class EqUpdateService:

    @staticmethod
    def update_eq(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: EqUpdateRequest,
    ) -> EqUpdateResponse:

        eq_img_bytes = (
            base64.b64decode(payload.eqImg)
            if payload.eqImg else None
        )


        sql = text("""
            EXEC dbo.SP_CD_EQ_UPDATE
                 @PROD_EQ_NO = :prod_eq_no,
                 @EQ_MDL_NM = :eq_mdl_nm,
                 @EQ_NM = :eq_nm,
                 @EQ_SZ_NM = :eq_sz_nm,
                 @MN_MTR_CSM_CTNT = :mn_mtr_csm_ctnt,
                 @EQ_QTY = :eq_qty,
                 @EQ_MKR_NM = :eq_mkr_nm,
                 @EQ_PUR_AMT = :eq_pur_amt,
                 @EQ_PUR_YRMON = :eq_pur_yrmon,
                 @EQ_GRD_CD = :eq_grd_cd,
                 @BALL_STAR_AREA_CTNT = :ball_star_area_ctnt,
                 @USG_DESC = :usg_desc,
                 @EQ_LOC_CD = :eq_loc_cd,
                 @EQ_DESC = :eq_desc,
                 @INSP_DT = :insp_dt,
                 @EQ_IMG = :eq_img,

                 @EQ_TP_CD = :eq_tp_cd,
                 @LOGIN_USR_ID = :login_usr_id,
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {
            "prod_eq_no": payload.prodEqNo,
            "eq_mdl_nm": payload.eqMdlNm,
            "eq_nm": payload.eqNm,
            "eq_sz_nm": payload.eqSzNm,
            "mn_mtr_csm_ctnt": payload.mnMtrCsmCtnt,
            "eq_qty": payload.eqQty,
            "eq_mkr_nm": payload.eqMkrNm,
            "eq_pur_amt": payload.eqPurAmt,
            "eq_pur_yrmon": payload.eqPurYrmon,
            "eq_grd_cd": payload.eqGrdCd,
            "ball_star_area_ctnt": payload.ballStarAreaCtnt,
            "usg_desc": payload.usgDesc,
            "eq_loc_cd": payload.eqLocCd,
            "eq_desc": payload.eqDesc,
            "insp_dt": payload.inspDt,
            "eq_img": eq_img_bytes,

            "eq_tp_cd": payload.eqTpCd,
            "login_usr_id": login_usr_id,
            "chnl_cd": chnl_cd,
        })

        row = result.fetchone()
        db.commit()

        return EqUpdateResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )