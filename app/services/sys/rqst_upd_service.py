from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.rqst_upd_schema import (
    RqstUpdateRequest,
    RqstUpdateResponse,
)


class RqstUpdateService:

    @staticmethod
    def update_rqst(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
        payload: RqstUpdateRequest,
        upd_usr_id: str,
    ) -> RqstUpdateResponse:

        ntc_ans_upd_yn = "ntcAnsDesc" in payload.model_fields_set

        sql = text("""
            EXEC dbo.SP_SYS_RQST_UPDATE
                 @CHNL_CD        = :chnl_cd,
                 @NTC_NO         = :ntc_no,
                 @TIT_DESC       = :tit_desc,
                 @SUBJ_DESC      = :subj_desc,
                 @NTC_STS_CD     = :ntc_sts_cd,
                 @UPD_USR_ID     = :upd_usr_id,
                 @NTC_ANS_DESC   = :ntc_ans_desc,
                 @NTC_ANS_UPD_YN = :ntc_ans_upd_yn
        """)

        db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ntc_no": ntc_no,
                "tit_desc": payload.titDesc,
                "subj_desc": payload.subjDesc,
                "ntc_sts_cd": payload.ntcStsCd,
                "upd_usr_id": upd_usr_id,
                "ntc_ans_desc": payload.ntcAnsDesc,
                "ntc_ans_upd_yn": ntc_ans_upd_yn,
            }
        )
        db.commit()

        return RqstUpdateResponse(
            rtnCd="OK",
            rtnMsg="수정 성공",
        )
