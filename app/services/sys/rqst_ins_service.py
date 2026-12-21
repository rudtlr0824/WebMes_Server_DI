from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.rqst_ins_schema import (
    RqstInsertData,
    RqstInsertRequest,
    RqstInsertResponse,
)


class RqstInsertService:

    @staticmethod
    def insert_rqst(
        *,
        db: Session,
        chnl_cd: str,
        payload: RqstInsertRequest,
        login_usr_id: str,
    ) -> RqstInsertResponse:

        sql = text("""
            EXEC dbo.SP_SYS_RQST_INSERT
                 @CHNL_CD      = :chnl_cd,
                 @TIT_DESC     = :tit_desc,
                 @SUBJ_DESC    = :subj_desc,
                 @FILE_NM      = :file_nm,
                 @NTC_FILE     = :ntc_file,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "tit_desc": payload.titDesc,
                "subj_desc": payload.subjDesc,
                "file_nm": payload.fileNm,
                "ntc_file": payload.ntcFile,
                "login_usr_id": login_usr_id,
            }
        )
        row = result.fetchone()
        db.commit()

        return RqstInsertResponse(
            data=RqstInsertData(ntcNo=row.NTC_NO),
            rtnCd="OK",
            rtnMsg="등록 성공",
        )
