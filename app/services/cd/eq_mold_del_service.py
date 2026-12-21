from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.eq_mold_del_schema import (
    EqMoldDeleteRequest,
    EqMoldDeleteResponse,
)


class EqMoldDeleteService:

    @staticmethod
    def delete_eq_mold(
        *,
        db: Session,
        chnl_cd: str,
        payload: EqMoldDeleteRequest,
    ) -> EqMoldDeleteResponse:

        sql = text("""
            EXEC dbo.SP_CD_EQ_MOLD_DELETE
                 @CHNL_CD  = :chnl_cd,
                 @EQ_NO    = :eq_no,
                 @MOLD_CD  = :mold_cd,
                 @MOLD_SEQ = :mold_seq
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "eq_no": payload.eqNo,
            "mold_cd": payload.moldCd,
            "mold_seq": payload.moldSeq,
        })

        row = result.fetchone()
        db.commit()

        return EqMoldDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )