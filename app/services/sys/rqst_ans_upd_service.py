from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.sys.rqst_ans_upd_schema import (
    RqstAnsUpdateRequest,
    RqstAnsUpdateResponse,
)


class RqstAnsUpdateService:

    @staticmethod
    def update_rqst_answer(
        *,
        db: Session,
        chnl_cd: str,
        ntc_no: int,
        payload: RqstAnsUpdateRequest,
        upd_usr_id: str,
    ) -> RqstAnsUpdateResponse:

        sql = text("""
            EXEC dbo.SP_SYS_RQST_ANS_UPDATE
                 @CHNL_CD      = :chnl_cd,
                 @NTC_NO       = :ntc_no,
                 @NTC_ANS_DESC = :ntc_ans_desc,
                 @UPD_USR_ID   = :upd_usr_id
        """)

        db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "ntc_no": ntc_no,
                "ntc_ans_desc": payload.ntcAnsDesc,
                "upd_usr_id": upd_usr_id,
            },
        )
        db.commit()

        return RqstAnsUpdateResponse(
            rtnCd="OK",
            rtnMsg="답변 저장 성공",
        )
