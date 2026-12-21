from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.eq_mold_ins_schema import (
    EqMoldInsertRequest,
    EqMoldInsertResponse,
)


class EqMoldInsertService:

    @staticmethod
    def insert_eq_mold(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: EqMoldInsertRequest,
    ) -> EqMoldInsertResponse:

        sql = text("""
            EXEC dbo.SP_CD_EQ_MOLD_INSERT
                 @CHNL_CD = :chnl_cd,
                 @EQ_NO = :eq_no,
                 @MOLD_CD = :mold_cd,
                 @MOLD_SEQ = :mold_seq,
                 @LOGIN_USR_ID = :login_usr_id
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "eq_no": payload.eqNo,
            "mold_cd": payload.moldCd,
            "mold_seq": payload.moldSeq,
            "login_usr_id": login_usr_id,
        })

        row = result.fetchone()
        db.commit()

        return EqMoldInsertResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )