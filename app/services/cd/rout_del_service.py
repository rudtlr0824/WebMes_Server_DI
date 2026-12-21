from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.rout_del_schema import RoutDeleteResponse


class RoutDeleteService:

    @staticmethod
    def delete_rout(
        *,
        db: Session,
        chnl_cd: str,
        rout_cd: str,
    ) -> RoutDeleteResponse:

        sql = text("""
            EXEC dbo.SP_CD_ROUT_DELETE
                 @CHNL_CD = :chnl_cd,
                 @ROUT_CD = :rout_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "rout_cd": rout_cd,
            },
        )

        row = result.fetchone()
        db.commit()

        return RoutDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )