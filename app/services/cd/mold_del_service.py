from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.mold_del_schema import (
    MoldDeleteRequest,
    MoldDeleteResponse,
)


class MoldDeleteService:

    @staticmethod
    def delete_mold(
        *,
        db: Session,
        chnl_cd: str,
        payload: MoldDeleteRequest,
    ) -> MoldDeleteResponse:

        sql = text("""
            EXEC dbo.SP_CD_MOLD_DELETE
                 @CHNL_CD = :chnl_cd,
                 @GBN = :gbn
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "gbn": payload.gbn,
        })

        row = result.fetchone()
        db.commit()

        return MoldDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )