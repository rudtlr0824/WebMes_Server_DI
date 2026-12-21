from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
from app.schemas.cd.eq_ins_schema import (
    EqInsertRequest,
    EqInsertResponse,
)
import base64
import binascii


class EqInsertService:

    @staticmethod
    def insert_eq(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: EqInsertRequest,
    ) -> EqInsertResponse:

        # -------------------------------
        # 🔥 안전한 Base64 변환 함수
        # -------------------------------
        def decode_base64_safe(value: str | None):
            if not value:
                return None

            try:
                # data:image/png;base64 제거
                if "," in value:
                    value = value.split(",")[1]

                # padding 자동 보정
                missing_padding = len(value) % 4
                if missing_padding:
                    value += "=" * (4 - missing_padding)

                return base64.b64decode(value)

            except (binascii.Error, ValueError):
                raise HTTPException(
                    status_code=400,
                    detail="이미지(Base64) 형식이 올바르지 않습니다."
                )

        # 🔥 안전 처리 적용
        eq_img_bytes = decode_base64_safe(payload.eqImg)
   

        sql = text("""
            EXEC dbo.SP_CD_EQ_INSERT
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

        if not row:
            raise HTTPException(
                status_code=500,
                detail="프로시저 실행 결과가 없습니다."
            )

        return EqInsertResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )