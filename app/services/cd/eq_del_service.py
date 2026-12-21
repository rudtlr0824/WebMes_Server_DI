from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.eq_del_schema import EqDeleteResponse


class EqDeleteService:

    @staticmethod
    def delete_eq(
        *,
        db: Session,
        chnl_cd: str,
        prod_eq_no: str,
    ) -> EqDeleteResponse:

        sql = text("""
            EXEC dbo.SP_CD_EQ_DELETE
                 @PROD_EQ_NO = :prod_eq_no,
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(
            sql,
            {
                "prod_eq_no": prod_eq_no,
                "chnl_cd": chnl_cd,
            },
        )

        row = result.fetchone()
        db.commit()

        return EqDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )